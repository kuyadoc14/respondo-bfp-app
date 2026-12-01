package com.bfp.alert;

import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.TextView;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.activity.OnBackPressedCallback;
import androidx.fragment.app.Fragment;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.google.android.gms.maps.CameraUpdateFactory;
import com.google.android.gms.maps.GoogleMap;
import com.google.android.gms.maps.OnMapReadyCallback;
import com.google.android.gms.maps.SupportMapFragment;
import com.google.android.gms.maps.model.BitmapDescriptor;
import com.google.android.gms.maps.model.BitmapDescriptorFactory;
import com.google.android.gms.maps.model.LatLng;
import com.google.android.gms.maps.model.Marker;
import com.google.android.gms.maps.model.MarkerOptions;
import com.google.android.gms.maps.model.Polyline;
import com.google.android.gms.maps.model.PolylineOptions;
import com.google.firebase.auth.FirebaseAuth;
import com.google.firebase.firestore.DocumentSnapshot;
import com.google.firebase.firestore.FirebaseFirestore;
import com.google.firebase.firestore.ListenerRegistration;
import com.google.firebase.firestore.Query;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class AdminDashboardFragment extends Fragment implements OnMapReadyCallback {

    private FirebaseFirestore db;
    private ListenerRegistration listenerReg;

    private AlertAdapter adapter;
    private final List<Map<String, Object>> alertList = new ArrayList<>();
    private final List<String> alertIds = new ArrayList<>();

    private GoogleMap googleMap;
    private final Map<String, Marker> markerMap = new HashMap<>();
    private Polyline currentRoute = null;
    private Marker stationMarker = null;
    private boolean mapInitialized = false;

    private RecyclerView recyclerView;
    private FrameLayout mapContainer;
    private TextView tvAlertCount;
    private TextView btnTabList, btnTabMap;

    // ── Resolved securely via ApiSecurityConfig ─────────────────────
    private static final String MAPS_API_KEY = ApiSecurityConfig.getMapsApiKey();

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater,
                             @Nullable ViewGroup container,
                             @Nullable Bundle savedInstanceState) {
        View view = inflater.inflate(R.layout.activity_admin_dashboard, container, false);

        // Apply system bar insets immediately so the header never jumps during async auth checks
        SystemBarUtils.applyTopInsetPadding(view.findViewById(R.id.headerLayout));
        SystemBarUtils.applyBottomInsetPadding(view.findViewById(R.id.recyclerView));
        SystemBarUtils.applyBottomInsetPadding(view.findViewById(R.id.mapContainer));

        if (FirebaseAuth.getInstance().getCurrentUser() == null) {
            ((MainActivity) requireActivity()).openAdminLogin();
            return view;
        }

        AdminAccess.check(FirebaseAuth.getInstance().getCurrentUser(), (isAdmin, error) -> {
            if (!isAdded()) return;
            if (error != null || !isAdmin) {
                if (error != null) {
                    Toast.makeText(requireContext(),
                            AdminAccess.getVerificationErrorMessage(error),
                            Toast.LENGTH_LONG).show();
                }
                ((MainActivity) requireActivity()).openAdminLogin();
                return;
            }
            initializeDashboard(view);
        });
        return view;
    }

    private void initializeDashboard(View view) {
        requireActivity().getOnBackPressedDispatcher().addCallback(
                getViewLifecycleOwner(),
                new OnBackPressedCallback(true) {
                    @Override
                    public void handleOnBackPressed() {
                        FirebaseAuth.getInstance().signOut();
                        ((MainActivity) requireActivity()).returnToMain();
                    }
                });

        db = FirebaseFirestore.getInstance();
        tvAlertCount = view.findViewById(R.id.tvAlertCount);
        recyclerView = view.findViewById(R.id.recyclerView);
        mapContainer = view.findViewById(R.id.mapContainer);
        btnTabList = view.findViewById(R.id.btnTabList);
        btnTabMap = view.findViewById(R.id.btnTabMap);

        recyclerView.setLayoutManager(new LinearLayoutManager(requireContext()));
        adapter = new AlertAdapter(alertList, alertIds, db);
        recyclerView.setAdapter(adapter);

        initMapFragment();

        btnTabList.setOnClickListener(v -> showListView());
        btnTabMap.setOnClickListener(v -> showMapView());

        View btnBack = view.findViewById(R.id.btnBack);
        if (btnBack != null) {
            btnBack.setOnClickListener(v -> {
                FirebaseAuth.getInstance().signOut();
                ((MainActivity) requireActivity()).returnToMain();
            });
        }

        view.findViewById(R.id.btnManageFirstAid).setOnClickListener(v ->
                ((MainActivity) requireActivity()).openAdminFirstAid());

        view.findViewById(R.id.btnAdminLogout).setOnClickListener(v -> {
            FirebaseAuth.getInstance().signOut();
            ((MainActivity) requireActivity()).returnToMain();
        });

        listenForAlerts();
    }

    private void initMapFragment() {
        SupportMapFragment mapFragment = (SupportMapFragment) getChildFragmentManager()
                .findFragmentById(R.id.mapContainer);

        if (mapFragment == null) {
            mapFragment = SupportMapFragment.newInstance();
            getChildFragmentManager()
                    .beginTransaction()
                    .replace(R.id.mapContainer, mapFragment)
                    .commit();
        }

        mapFragment.getMapAsync(this);
    }

    private void showListView() {
        recyclerView.setVisibility(View.VISIBLE);
        mapContainer.setVisibility(View.GONE);
        btnTabList.setBackground(requireContext().getDrawable(R.drawable.bg_tab_selected));
        btnTabList.setTextColor(0xFFFFFFFF);
        btnTabMap.setBackground(requireContext().getDrawable(R.drawable.bg_tab_unselected));
        btnTabMap.setTextColor(0xFF6B7280);
    }

    private void showMapView() {
        recyclerView.setVisibility(View.GONE);
        mapContainer.setVisibility(View.VISIBLE);
        btnTabList.setBackground(requireContext().getDrawable(R.drawable.bg_tab_unselected));
        btnTabList.setTextColor(0xFF6B7280);
        btnTabMap.setBackground(requireContext().getDrawable(R.drawable.bg_tab_selected));
        btnTabMap.setTextColor(0xFFFFFFFF);

        if (!mapInitialized && googleMap != null) {
            mapInitialized = true;
            updateMapMarkers();
        }
    }

    private void listenForAlerts() {
        listenerReg = db.collection("sos_alerts")
                .orderBy("timestamp", Query.Direction.DESCENDING)
                .addSnapshotListener((snapshots, e) -> {
                    if (e != null || snapshots == null) return;

                    alertList.clear();
                    alertIds.clear();

                    int activeCount = 0;
                    for (DocumentSnapshot doc : snapshots.getDocuments()) {
                        alertList.add(doc.getData());
                        alertIds.add(doc.getId());
                        if ("active".equals(doc.getString("status"))) {
                            activeCount++;
                        }
                    }

                    tvAlertCount.setText(getString(R.string.admin_active_alerts, activeCount));
                    View liveDot = getView() != null ? getView().findViewById(R.id.viewLiveDot) : null;
                    if (liveDot != null) {
                        if (activeCount > 0) {
                            if (liveDot.getAnimation() == null) {
                                liveDot.startAnimation(android.view.animation.AnimationUtils.loadAnimation(
                                        requireContext(), R.anim.pulse_dot));
                            }
                        } else {
                            liveDot.clearAnimation();
                        }
                    }
                    adapter.notifyDataSetChanged();

                    if (mapInitialized && googleMap != null) {
                        updateMapMarkers();
                    }
                });
    }

    @Override
    public void onMapReady(GoogleMap map) {
        googleMap = map;
        googleMap.setMapType(GoogleMap.MAP_TYPE_NORMAL);
        googleMap.getUiSettings().setZoomControlsEnabled(true);
        googleMap.getUiSettings().setCompassEnabled(true);

        googleMap.moveCamera(CameraUpdateFactory.newLatLngZoom(
                new LatLng(12.8797, 121.7740), 6f));

        googleMap.setOnMarkerClickListener(marker -> {
            if ("station".equals(marker.getTag())) {
                marker.showInfoWindow();
                return true;
            }

            String alertId = (String) marker.getTag();
            if (alertId == null) return false;

            for (int i = 0; i < alertIds.size(); i++) {
                if (alertIds.get(i).equals(alertId)) {
                    showAlertDialog(alertId, alertList.get(i));
                    break;
                }
            }
            return true;
        });

        if (mapContainer.getVisibility() == View.VISIBLE) {
            mapInitialized = true;
            updateMapMarkers();
        }
    }

    private void updateMapMarkers() {
        if (googleMap == null) return;
        Context context = getContext();
        if (context == null) return;

        for (Marker marker : markerMap.values()) {
            marker.remove();
        }
        markerMap.clear();

        LatLng firstActivePos = null;
        LatLng firstAlertPos = null;

        for (int i = 0; i < alertList.size(); i++) {
            Map<String, Object> alert = alertList.get(i);
            if (alert == null) continue;

            Number latNum = (Number) alert.get("latitude");
            Number lngNum = (Number) alert.get("longitude");
            if (latNum == null || lngNum == null) continue;

            double lat = latNum.doubleValue();
            double lng = lngNum.doubleValue();
            if (lat == 0 && lng == 0) continue;

            String status = alert.get("status") != null ? String.valueOf(alert.get("status")).trim() : "";
            boolean isResolved = "resolved".equalsIgnoreCase(status);
            boolean isDeployed = "deployed".equalsIgnoreCase(status);
            boolean isActive = "active".equalsIgnoreCase(status) || (!isResolved && !isDeployed);

            BitmapDescriptor icon;
            float zIndex;
            float alpha;
            String title;
            String snippet;

            if (isActive) {
                icon = AlertMarkerHelper.getActiveMarkerIcon(context);
                zIndex = AlertMarkerHelper.ACTIVE_Z_INDEX;
                alpha = AlertMarkerHelper.ACTIVE_ALPHA;
                title = "🔴 ACTIVE ALERT";
                snippet = "Status: Active (Pending Dispatch)";
            } else if (isDeployed) {
                icon = AlertMarkerHelper.getDeployedMarkerIcon(context);
                zIndex = AlertMarkerHelper.DEPLOYED_Z_INDEX;
                alpha = AlertMarkerHelper.DEPLOYED_ALPHA;
                title = "🔵 DEPLOYED";
                snippet = "Status: Responders En Route";
            } else {
                icon = AlertMarkerHelper.getResolvedMarkerIcon(context);
                zIndex = AlertMarkerHelper.RESOLVED_Z_INDEX;
                alpha = AlertMarkerHelper.RESOLVED_ALPHA;
                title = "🟢 Resolved";
                snippet = "Status: Resolved";
            }

            LatLng pos = new LatLng(lat, lng);
            if (isActive && firstActivePos == null) {
                firstActivePos = pos;
            }
            if (firstAlertPos == null) {
                firstAlertPos = pos;
            }

            Marker marker = googleMap.addMarker(new MarkerOptions()
                    .position(pos)
                    .title(title)
                    .snippet(snippet)
                    .icon(icon)
                    .anchor(AlertMarkerHelper.ANCHOR_U, AlertMarkerHelper.ANCHOR_V)
                    .zIndex(zIndex)
                    .alpha(alpha));
            if (marker != null) {
                marker.setTag(alertIds.get(i));
                markerMap.put(alertIds.get(i), marker);
            }
        }

        LatLng zoomTarget = firstActivePos != null ? firstActivePos : firstAlertPos;
        if (zoomTarget != null) {
            googleMap.moveCamera(CameraUpdateFactory.newLatLngZoom(zoomTarget, 11f));
        }
    }

    private void showAlertDialog(String alertId, Map<String, Object> data) {
        requireActivity().getSupportFragmentManager().beginTransaction()
                .replace(R.id.fragmentContainer, AlertDetailFragment.newInstance(alertId, data))
                .addToBackStack("alert_detail")
                .commit();
    }

    @Override
    public void onDestroyView() {
        super.onDestroyView();
        if (listenerReg != null) {
            listenerReg.remove();
        }
    }

    public static String decodePolyline(String encoded) {
        if (encoded == null || encoded.isEmpty()) return "";
        List<LatLng> points = new ArrayList<>();
        int index = 0;
        int len = encoded.length();
        int lat = 0;
        int lng = 0;

        while (index < len) {
            int b, shift = 0, result = 0;
            do {
                b = encoded.charAt(index++) - 63;
                result |= (b & 0x1f) << shift;
                shift += 5;
            } while (b >= 0x20);
            int dlat = ((result & 1) != 0) ? ~(result >> 1) : (result >> 1);
            lat += dlat;

            shift = 0;
            result = 0;
            do {
                b = encoded.charAt(index++) - 63;
                result |= (b & 0x1f) << shift;
                shift += 5;
            } while (b >= 0x20);
            int dlng = ((result & 1) != 0) ? ~(result >> 1) : (result >> 1);
            lng += dlng;

            points.add(new LatLng(lat / 1e5, lng / 1e5));
        }
        return "";
    }
}
