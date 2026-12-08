package com.thecarlauncher.mib;

import android.content.Context;

import com.thecarlauncher.util.Prefs;

/**
 * Which visual theme is active. Loaded once when the activity is (re)created, like the ambient
 * colour, and read by {@link Mib} and the screens. MIB is the default and behaves exactly as before;
 * MMI is the Audi-style theme and is filled in over the following phases.
 */
public final class Skin {
    /** Active theme id, one of {@link Prefs#SKIN_MIB} / {@link Prefs#SKIN_MMI}. */
    private static String current = Prefs.SKIN_MIB;

    private Skin() {}

    public static void load(Context c) {
        String v = Prefs.str(c, Prefs.SKIN, Prefs.SKIN_MIB);
        current = Prefs.SKIN_MMI.equals(v) ? Prefs.SKIN_MMI : Prefs.SKIN_MIB;
    }

    public static boolean isMmi() {
        return Prefs.SKIN_MMI.equals(current);
    }
}
