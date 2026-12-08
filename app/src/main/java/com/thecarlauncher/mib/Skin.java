package com.thecarlauncher.mib;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.Drawable;

import java.io.InputStream;

import com.thecarlauncher.util.Prefs;

/**
 * Which visual theme is active. Loaded once when the activity is (re)created, like the ambient
 * colour, and read by {@link Mib} and the screens. MIB is the default and behaves exactly as before;
 * MMI is the Audi-style theme and is filled in over the following phases.
 */
public final class Skin {
    /** Active theme id, one of {@link Prefs#SKIN_MIB} / {@link Prefs#SKIN_MMI}. */
    private static String current = Prefs.SKIN_MIB;

    // MMI (MIB3, 2021) colours sampled from the simulator's home screen.
    /** Thin bottom line of each function tile. */
    public static final int LINE_ORANGE = 0xFFFABB25;   // Radio, Media
    public static final int LINE_GREEN = 0xFF83B60A;    // Phone
    public static final int LINE_CYAN = 0xFF1099AD;     // Navigation
    public static final int LINE_RED = 0xFFA50606;      // Car
    public static final int LINE_WHITE = 0xFFFFFFFF;    // Favourites, Settings, Help
    /** Left shortcut bar: idle button, selected button, bright edge of the selected one. */
    public static final int SIDE_BG = 0xFF121212;
    public static final int SIDE_SELECTED = 0xFF272727;
    public static final int SIDE_EDGE = 0xFFA8A8A8;

    private Skin() {}

    public static void load(Context c) {
        String v = Prefs.str(c, Prefs.SKIN, Prefs.SKIN_MIB);
        current = Prefs.SKIN_MMI.equals(v) ? Prefs.SKIN_MMI : Prefs.SKIN_MIB;
        Mib.applyPalette(isMmi());
    }

    /**
     * An optional picture from assets/ (e.g. "mmi/tiles/radio.webp"), or null when it is not
     * there, so the app keeps working without the MMI artwork.
     */
    public static Drawable asset(Context c, String path) {
        InputStream in = null;
        try {
            in = c.getAssets().open(path);
            Bitmap b = BitmapFactory.decodeStream(in);
            return b == null ? null : new BitmapDrawable(c.getResources(), b);
        } catch (Exception e) {
            return null;
        } finally {
            if (in != null) try { in.close(); } catch (Exception ignored) { }
        }
    }

    public static boolean isMmi() {
        return Prefs.SKIN_MMI.equals(current);
    }
}
