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

    private BicolRegionGeofence() {}

    public static boolean isInsideBicolRegion(double lat, double lng) {
        if (Double.isNaN(lat) || Double.isNaN(lng)) return false;
        if (lat == 0.0 && lng == 0.0) return false;
        return lat >= MIN_LAT && lat <= MAX_LAT
                && lng >= MIN_LNG && lng <= MAX_LNG;
    }
}
