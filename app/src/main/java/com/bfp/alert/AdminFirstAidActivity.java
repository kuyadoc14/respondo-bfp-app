package com.bfp.alert;

import android.content.Intent;
import android.os.Bundle;
import android.util.Log;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.ImageButton;
import android.widget.TextView;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.google.firebase.firestore.FirebaseFirestore;
import com.google.firebase.firestore.ListenerRegistration;
import com.google.firebase.firestore.QueryDocumentSnapshot;

import java.util.ArrayList;
import java.util.List;

public class AdminFirstAidActivity extends AppCompatActivity {

    private static final String TAG = "AdminFirstAidAct";
    private FirebaseFirestore db;
    private ListenerRegistration itemsListener;
    private final List<FirstAidItem> items = new ArrayList<>();
    private AdminFirstAidAdapter adapter;

    @Override
    protected void attachBaseContext(android.content.Context newBase) {
        super.attachBaseContext(LocaleHelper.wrapContext(newBase));
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_admin_first_aid);

        db = FirebaseFirestore.getInstance();

        // Back button is now a LinearLayout
        findViewById(R.id.btnBack)
                .setOnClickListener(v -> {
                    finish();
                    overridePendingTransition(0, 0);
                });

        SystemBarUtils.applyTopInsetPadding(findViewById(R.id.headerLayout));
        RecyclerView recycler =
                findViewById(R.id.recyclerAdminFirstAid);
        SystemBarUtils.applyBottomInsetPadding(recycler);
        recycler.setLayoutManager(
                new LinearLayoutManager(this));

        adapter = new AdminFirstAidAdapter(items,
                item -> {
                    Intent intent = new Intent(
                            this, FirstAidEditorActivity.class);
                    intent.putExtra("mode",        "edit");
                    intent.putExtra("id",          item.id);
                    intent.putExtra("title",       item.title);
                    intent.putExtra("category",    item.category);
                    intent.putExtra("description", item.description);
                    intent.putExtra("videoUrl",    item.videoUrl);
                    intent.putExtra("iconEmoji",   item.iconEmoji);
                    intent.putExtra("storageVideoUrl",
                            item.storageVideoUrl != null
                                    ? item.storageVideoUrl : "");
                    intent.putStringArrayListExtra("steps",
                            new ArrayList<>(item.steps != null
                                    ? item.steps : new ArrayList<>()));
                    intent.putStringArrayListExtra("photoUrls",
                            new ArrayList<>(item.photoUrls != null
                                    ? item.photoUrls : new ArrayList<>()));
                    startActivity(intent);
                    overridePendingTransition(0, 0);
                },
                item -> db.collection("first_aid")
                        .document(item.id)
                        .delete()
                        .addOnSuccessListener(u -> {
                            if (!isFinishing() && !isDestroyed()) {
                                Toast.makeText(this, "Deleted.", Toast.LENGTH_SHORT).show();
                            }
                        })
                        .addOnFailureListener(e -> {
                            if (!isFinishing() && !isDestroyed()) {
                                Toast.makeText(this, "Failed: " + e.getMessage(), Toast.LENGTH_SHORT).show();
                            }
                        })
        );
        recycler.setAdapter(adapter);

        findViewById(R.id.btnAddFirstAid)
                .setOnClickListener(v -> {
                    Intent intent = new Intent(
                            this, FirstAidEditorActivity.class);
                    intent.putExtra("mode", "add");
                    startActivity(intent);
                    overridePendingTransition(0, 0);
                });

        loadItems();
    }

    private void loadItems() {
        itemsListener = db.collection("first_aid")
                .orderBy("title")
                .addSnapshotListener((snapshots, e) -> {
                    if (e != null || snapshots == null || isFinishing() || isDestroyed()) return;

                    List<FirstAidItem> newItems = new ArrayList<>();
                    for (QueryDocumentSnapshot doc : snapshots) {
                        try {
                            FirstAidItem item = doc.toObject(FirstAidItem.class);
                            if (item != null) {
                                item.id = doc.getId();
                                newItems.add(item);
                            }
                        } catch (Exception ex) {
                            Log.e(TAG, "Error deserializing doc: " + doc.getId(), ex);
                        }
                    }

                    items.clear();
                    items.addAll(newItems);

                    // Update count label
                    TextView tvCount = findViewById(R.id.tvItemCount);
                    if (tvCount != null) {
                        tvCount.setText(items.size() + " guide" + (items.size() != 1 ? "s" : ""));
                    }

                    if (adapter != null) {
                        adapter.notifyDataSetChanged();
                    }
                });
    }

    @Override
    protected void onDestroy() {
        if (itemsListener != null) {
            itemsListener.remove();
            itemsListener = null;
        }
        super.onDestroy();
    }

    // Inner adapter for admin list (with edit/delete buttons)
    static class AdminFirstAidAdapter
            extends RecyclerView.Adapter<AdminFirstAidAdapter.VH> {

        interface OnEdit   { void onEdit(FirstAidItem item); }
        interface OnDelete { void onDelete(FirstAidItem item); }

        private final List<FirstAidItem> items;
        private final OnEdit   onEdit;
        private final OnDelete onDelete;
        private int lastAnimatedPosition = -1;

        AdminFirstAidAdapter(List<FirstAidItem> items,
                             OnEdit onEdit, OnDelete onDelete) {
            this.items    = items;
            this.onEdit   = onEdit;
            this.onDelete = onDelete;
        }

        @NonNull
        @Override
        public VH onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            View v = LayoutInflater.from(parent.getContext())
                    .inflate(R.layout.item_first_aid_admin, parent, false);
            return new VH(v);
        }

        @Override
        public void onBindViewHolder(@NonNull VH h, int position) {
            FirstAidItem item = items.get(position);
            h.tvAdminIcon.setText(item.iconEmoji != null ? item.iconEmoji : "🩺");
            h.tvAdminTitle.setText(item.title);
            h.tvAdminCategory.setText(item.category);
            h.btnEdit.setOnClickListener(v   -> onEdit.onEdit(item));
            h.btnAdminDelete.setOnClickListener(v -> onDelete.onDelete(item));

            if (position > lastAnimatedPosition) {
                h.itemView.setAlpha(0f);
                h.itemView.setTranslationY(24f);
                h.itemView.animate()
                        .alpha(1f)
                        .translationY(0f)
                        .setDuration(280)
                        .setStartDelay(Math.min(position * 35L, 300L))
                        .setInterpolator(new android.view.animation.DecelerateInterpolator())
                        .start();
                lastAnimatedPosition = position;
            }
        }

        @Override public int getItemCount() { return items.size(); }

        static class VH extends RecyclerView.ViewHolder {
            TextView tvAdminIcon, tvAdminTitle,
                    tvAdminCategory;
            ImageButton btnEdit;
            ImageButton btnAdminDelete;

            VH(View v) {
                super(v);
                tvAdminIcon     =
                        v.findViewById(R.id.tvAdminIcon);
                tvAdminTitle    =
                        v.findViewById(R.id.tvAdminTitle);
                tvAdminCategory =
                        v.findViewById(R.id.tvAdminCategory);
                btnEdit         =
                        v.findViewById(R.id.btnAdminEdit);
                btnAdminDelete  =
                        v.findViewById(R.id.btnAdminDelete);
            }
        }
    }
}
