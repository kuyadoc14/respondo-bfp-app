package com.bfp.alert;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.Configuration;

import androidx.appcompat.app.AppCompatDelegate;
import androidx.core.os.LocaleListCompat;

import java.util.Locale;

/**
 * Manages in-app language switching between English ("en") and Tagalog ("tl").
 * Uses both Configuration wrapping (attachBaseContext) and AppCompatDelegate
 * so translations apply reliably across all Android OS versions.
 */
public final class LocaleHelper {

    public static final String LANG_EN = "en";
    public static final String LANG_TL = "tl";

    private static final String PREFS = "bfp_prefs";
    private static final String KEY_LANGUAGE = "app_language";

    private LocaleHelper() {}

    public static String getSavedLanguage(Context context) {
        if (context == null) return LANG_EN;
        SharedPreferences prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        return prefs.getString(KEY_LANGUAGE, LANG_EN);
    }

    public static boolean isTagalog(Context context) {
        return LANG_TL.equals(getSavedLanguage(context));
    }

    public static Context wrapContext(Context base) {
        if (base == null) return null;
        String lang = getSavedLanguage(base);
        Locale locale = LANG_TL.equals(lang) ? new Locale("tl") : Locale.ENGLISH;
        Locale.setDefault(locale);

        Configuration config = new Configuration(base.getResources().getConfiguration());
        config.setLocale(locale);
        config.setLayoutDirection(locale);
        return base.createConfigurationContext(config);
    }

    public static void applySavedLocale(Context context) {
        String lang = getSavedLanguage(context);
        LocaleListCompat target = LocaleListCompat.forLanguageTags(lang);
        LocaleListCompat current = AppCompatDelegate.getApplicationLocales();
        if (!target.equals(current)) {
            AppCompatDelegate.setApplicationLocales(target);
        }
    }

    public static void setLanguage(Activity activity, String langCode) {
        if (activity == null) return;
        String normalized = LANG_TL.equals(langCode) ? LANG_TL : LANG_EN;
        activity.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
                .edit()
                .putString(KEY_LANGUAGE, normalized)
                .apply();

        Locale locale = LANG_TL.equals(normalized) ? new Locale("tl") : Locale.ENGLISH;
        Locale.setDefault(locale);

        LocaleListCompat target = LocaleListCompat.forLanguageTags(normalized);
        LocaleListCompat current = AppCompatDelegate.getApplicationLocales();
        if (!target.equals(current)) {
            AppCompatDelegate.setApplicationLocales(target);
        } else {
            activity.recreate();
        }
    }
}
