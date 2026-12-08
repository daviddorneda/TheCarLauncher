package com.thecarlauncher.mib;

import android.content.Context;
import android.graphics.drawable.Drawable;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.TextView;

/** MENU tile: gradient square with a line icon, blue underline and a bold caption beneath. */
public class MibTile extends ViewGroup {
    final FrameLayout box;
    final ImageView icon;
    final View line;
    final TextView label;
    private final boolean appIcon;
    private boolean artwork;

    public MibTile(Context c, String text, int iconRes) {
        this(c, text, c.getDrawable(iconRes), false);
    }

    public MibTile(Context c, String text, Drawable d, boolean appIcon) {
        super(c);
        this.appIcon = appIcon;
        box = new FrameLayout(c);
        box.setBackground(Mib.tile(c));
        box.setDuplicateParentStateEnabled(true);
        icon = new ImageView(c);
        icon.setImageDrawable(d);
        icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
        if (!appIcon) icon.setImageTintList(android.content.res.ColorStateList.valueOf(Mib.WHITE));
        box.addView(icon, new FrameLayout.LayoutParams(0, 0, Skin.isMmi() ? (Gravity.TOP | Gravity.CENTER_HORIZONTAL) : Gravity.CENTER));
        addView(box);
        line = new View(c);
        line.setBackgroundColor(Skin.isMmi() ? Skin.LINE_WHITE : Mib.BLUE);
        addView(line);
        label = Mib.text(c, text, 27, Skin.isMmi() ? Mib.regular(c) : Mib.bold(c), Mib.WHITE);
        label.setGravity(Gravity.CENTER);
        if (!Skin.isMmi()) label.setShadowLayer(Mib.px(c, 2), 0, Mib.px(c, 1), 0xAA000000);
        addView(label);
        setClickable(true);
    }

    /** MENU tile using the factory 235×154 tile artwork (drawn edge to edge, untinted). */
    public static MibTile artwork(Context c, String text, int res) {
        MibTile t = new MibTile(c, text, c.getDrawable(res), true);
        t.artwork = true;
        t.icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
        if (Skin.isMmi()) {
            // MMI: illustration pinned to the top of the tile (gravity set in the constructor).
        } else {
            // The artwork carries generous padding; the factory tiles show the glyph a little larger.
            t.icon.setScaleX(1.15f);
            t.icon.setScaleY(1.15f);
        }
        return t;
    }

    /**
     * Like {@link #artwork(Context, String, int)}; under MMI it uses assets/mmi/tiles/&lt;mmiKey&gt;.webp
     * when present and a thin coloured line along the bottom edge.
     */
    public static MibTile artwork(Context c, String text, int res, String mmiKey, int mmiLine) {
        MibTile t = artwork(c, text, res);
        if (Skin.isMmi()) {
            Drawable d = mmiKey == null ? null : Skin.asset(c, "mmi/tiles/" + mmiKey + ".webp");
            if (d != null) t.icon.setImageDrawable(d);
            t.line.setBackgroundColor(mmiLine);
        }
        return t;
    }

    /** MMI: multi-colour underline (used by the "Phone apps" tile). */
    public MibTile lineGradient(int... colors) {
        line.setBackground(new android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT, colors));
        return this;
    }

    public void setText(String s) { label.setText(s); }

    public void setLabelSize(float refSize) { Mib.size(label, refSize); }

    /** Height of the caption area under the tile. */
    static int captionHeight(Context c) {
        return Mib.px(c, 50);
    }

    @Override
    protected void onMeasure(int w, int h) {
        Context c = getContext();
        boolean mmi = Skin.isMmi();
        int W = MeasureSpec.getSize(w), H = MeasureSpec.getSize(h);
        int lineH = mmi ? Math.max(2, Mib.px(c, 2)) : Math.max(2, Mib.px(c, 3));
        int cap = mmi ? (int) (W * 0.22f) : captionHeight(c);
        // MIB: caption under the tile. MMI: caption inside the tile, above the coloured line.
        int boxH = mmi ? H - lineH : H - cap - lineH;
        box.measure(MeasureSpec.makeMeasureSpec(W, MeasureSpec.EXACTLY), MeasureSpec.makeMeasureSpec(boxH, MeasureSpec.EXACTLY));
        int area = mmi ? boxH - cap : boxH;
        int is = (int) (Math.min(W, area) * (appIcon ? 0.5f : 0.66f));
        int iw = artwork ? W : is, ih = artwork ? (mmi ? Math.min(W / 2, area) : boxH) : is;
        int tm = (mmi && !artwork) ? Math.max(0, (area - ih) / 2) : 0;
        FrameLayout.LayoutParams ip = (FrameLayout.LayoutParams) icon.getLayoutParams();
        if (ip.width != iw || ip.height != ih || ip.topMargin != tm) {
            ip.width = iw;
            ip.height = ih;
            ip.topMargin = tm;
            ip.bottomMargin = 0;
            box.measure(MeasureSpec.makeMeasureSpec(W, MeasureSpec.EXACTLY), MeasureSpec.makeMeasureSpec(boxH, MeasureSpec.EXACTLY));
        }
        line.measure(MeasureSpec.makeMeasureSpec(W, MeasureSpec.EXACTLY), MeasureSpec.makeMeasureSpec(lineH, MeasureSpec.EXACTLY));
        if (mmi) {
            float sz = W * 0.114f, maxW = W - Mib.px(c, 16);
            label.setTextSize(TypedValue.COMPLEX_UNIT_PX, sz);
            float tw = label.getPaint().measureText(label.getText().toString());
            if (tw > maxW && tw > 0) label.setTextSize(TypedValue.COMPLEX_UNIT_PX, sz * maxW / tw);
        }
        label.measure(MeasureSpec.makeMeasureSpec(mmi ? W : W + Mib.px(c, 40), MeasureSpec.EXACTLY),
                MeasureSpec.makeMeasureSpec(cap, MeasureSpec.EXACTLY));
        setMeasuredDimension(W, H);
    }

    @Override
    protected void onLayout(boolean changed, int l, int t, int r, int b) {
        int W = r - l;
        int boxH = box.getMeasuredHeight();
        box.layout(0, 0, W, boxH);
        line.layout(0, boxH, W, boxH + line.getMeasuredHeight());
        int lw = label.getMeasuredWidth();
        int top = Skin.isMmi() ? boxH - label.getMeasuredHeight() : boxH + line.getMeasuredHeight();
        label.layout((W - lw) / 2, top, (W - lw) / 2 + lw, top + label.getMeasuredHeight());
    }
}
