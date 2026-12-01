package com.bfp.alert;

import android.app.Dialog;
import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.drawable.ColorDrawable;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.TextView;

import androidx.annotation.DrawableRes;
import androidx.annotation.NonNull;

import com.google.android.material.button.MaterialButton;

/**
 * Unified, modern rounded card dialog used across the Respondo BFP Android app
 * for security notices, location prompts, confirmations, and alerts.
 */
public final class RespondoNoticeDialog {

    public enum Style {
        SECURITY,
        LOCATION,
        WARNING,
        VOICE,
        INFO
    }

    private RespondoNoticeDialog() {}

    public static Dialog create(
            @NonNull Context context,
            @NonNull Style style,
            @NonNull String badge,
            @NonNull String title,
            @NonNull String message,
            @NonNull String primaryText,
            View.OnClickListener primaryListener,
            String secondaryText,
            View.OnClickListener secondaryListener,
            boolean cancelable,
            View customInputView) {

        Dialog dialog = new Dialog(context, R.style.Theme_Dialog_Custom);
        dialog.requestWindowFeature(Window.FEATURE_NO_TITLE);

        View root = LayoutInflater.from(context).inflate(R.layout.dialog_respondo_notice, null);
        dialog.setContentView(root);
        dialog.setCancelable(cancelable);
        dialog.setCanceledOnTouchOutside(cancelable);

        if (dialog.getWindow() != null) {
            dialog.getWindow().setBackgroundDrawable(new ColorDrawable(Color.TRANSPARENT));
            dialog.getWindow().setLayout(
                    (int) (context.getResources().getDisplayMetrics().widthPixels * 0.90f),
                    ViewGroup.LayoutParams.WRAP_CONTENT);
        }

        View topAccentBar = root.findViewById(R.id.noticeTopAccentBar);
        FrameLayout iconHalo = root.findViewById(R.id.noticeIconHalo);
        ImageView ivIcon = root.findViewById(R.id.noticeIcon);
        FrameLayout iconBg = root.findViewById(R.id.noticeIconBg);
        TextView tvBadge = root.findViewById(R.id.tvNoticeBadge);
        TextView tvTitle = root.findViewById(R.id.tvNoticeTitle);
        TextView tvMessage = root.findViewById(R.id.tvNoticeMessage);
        FrameLayout inputContainer = root.findViewById(R.id.noticeInputContainer);
        MaterialButton btnPrimary = root.findViewById(R.id.btnNoticePrimary);
        MaterialButton btnSecondary = root.findViewById(R.id.btnNoticeSecondary);

        @DrawableRes int iconRes = R.drawable.ic_info_circle;
        int accentColor = 0xFFCE2029;
        int tintBgColor = 0xFFFDE8E9;
        int haloBgColor = 0x1FCE2029;

        switch (style) {
            case SECURITY:
                iconRes = R.drawable.ic_privacy_shield;
                accentColor = 0xFFCE2029;
                tintBgColor = 0xFFFDE8E9;
                haloBgColor = 0x18CE2029;
                break;
            case LOCATION:
                iconRes = R.drawable.ic_location;
                accentColor = 0xFFEA580C;
                tintBgColor = 0xFFFFEDD5;
                haloBgColor = 0x18EA580C;
                break;
            case WARNING:
                iconRes = R.drawable.ic_report_alert;
                accentColor = 0xFFD97706;
                tintBgColor = 0xFFFEF3C7;
                haloBgColor = 0x18D97706;
                break;
            case VOICE:
                iconRes = R.drawable.ic_pixel_robot;
                accentColor = 0xFF10B981;
                tintBgColor = 0xFFD1FAE5;
                haloBgColor = 0x1810B981;
                break;
            case INFO:
                iconRes = R.drawable.ic_info_circle;
                accentColor = 0xFF2563EB;
                tintBgColor = 0xFFDBEAFE;
                haloBgColor = 0x182563EB;
                break;
        }

        if (topAccentBar != null) {
            topAccentBar.setBackgroundColor(accentColor);
        }
        if (iconHalo != null) {
            iconHalo.setBackgroundTintList(ColorStateList.valueOf(haloBgColor));
        }
        ivIcon.setImageResource(iconRes);
        ivIcon.setImageTintList(ColorStateList.valueOf(accentColor));
        iconBg.setBackgroundTintList(ColorStateList.valueOf(tintBgColor));
        tvBadge.setText(badge);
        tvBadge.setTextColor(accentColor);
        tvBadge.setBackgroundTintList(ColorStateList.valueOf(tintBgColor));
        btnPrimary.setBackgroundTintList(ColorStateList.valueOf(accentColor));

        root.setAlpha(0f);
        root.setScaleX(0.94f);
        root.setScaleY(0.94f);
        root.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(180).start();

        tvTitle.setText(title);
        tvMessage.setText(message);

        if (customInputView != null) {
            inputContainer.setVisibility(View.VISIBLE);
            inputContainer.removeAllViews();
            inputContainer.addView(customInputView);
        }

        btnPrimary.setText(primaryText);
        btnPrimary.setOnClickListener(v -> {
            if (primaryListener != null) {
                primaryListener.onClick(v);
            } else {
                dialog.dismiss();
            }
        });

        if (secondaryText != null && !secondaryText.isEmpty()) {
            btnSecondary.setVisibility(View.VISIBLE);
            btnSecondary.setText(secondaryText);
            btnSecondary.setOnClickListener(v -> {
                if (secondaryListener != null) {
                    secondaryListener.onClick(v);
                } else {
                    dialog.dismiss();
                }
            });
        } else {
            btnSecondary.setVisibility(View.GONE);
        }

        return dialog;
    }
}
