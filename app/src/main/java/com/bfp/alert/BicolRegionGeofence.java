package com.bfp.alert;

/**
 * Geographic boundary guard for Bicol Region (Region V, Philippines)
 * covering Camarines Norte, Camarines Sur, Albay, Sorsogon, Catanduanes, and Masbate.
 */
public final class BicolRegionGeofence {

    public static final double MIN_LAT = 11.70;
    public static final double MAX_LAT = 14.50;
    public static final double MIN_LNG = 122.30;
    public static final double MAX_LNG = 124.50;

    public static final String OUTSIDE_REGION_TITLE = "Outside Bicol Region";
    public static final String OUTSIDE_REGION_NOTICE =
            "SOS not sent: This system is limited to the Bicol Region (Region V) only. "
                    + "Your current location is outside the Bicol Region coverage area.";

    private BicolRegionGeofence() {}

    public static boolean isInsideBicolRegion(double lat, double lng) {
        if (Double.isNaN(lat) || Double.isNaN(lng)) return false;
        if (lat == 0.0 && lng == 0.0) return false;
        return lat >= MIN_LAT && lat <= MAX_LAT
                && lng >= MIN_LNG && lng <= MAX_LNG;
    }
}
