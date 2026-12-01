package com.bfp.alert;

/**
 * Geographic boundary guard for the Municipality of Daet, Camarines Norte, Philippines.
 */
public final class BicolRegionGeofence {

    public static final double MIN_LAT = 14.0550;
    public static final double MAX_LAT = 14.1500;
    public static final double MIN_LNG = 122.9000;
    public static final double MAX_LNG = 122.9950;

    public static final String OUTSIDE_REGION_TITLE = "Outside Daet Coverage Area";
    public static final String OUTSIDE_REGION_NOTICE =
            "SOS not sent: This system is limited to the Municipality of Daet, Camarines Norte only. "
                    + "Your current location is outside the Daet coverage area.";

    public static final String MOCK_LOCATION_TITLE = "Fake GPS / Mock Location Detected";
    public static final String MOCK_LOCATION_NOTICE =
            "SOS not sent: Mock location (Fake GPS) is currently active. "
                    + "Please disable Fake GPS or Mock Location in your device settings and try again.";

    private BicolRegionGeofence() {}

    @SuppressWarnings("deprecation")
    public static boolean isMockLocation(android.location.Location loc) {
        if (loc == null) return false;
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.S) {
            return loc.isMock();
        }
        return loc.isFromMockProvider();
    }

    public static boolean isInsideBicolRegion(double lat, double lng) {
        if (Double.isNaN(lat) || Double.isNaN(lng)) return false;
        if (lat == 0.0 && lng == 0.0) return false;
        return lat >= MIN_LAT && lat <= MAX_LAT
                && lng >= MIN_LNG && lng <= MAX_LNG;
    }
}
