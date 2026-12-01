package com.bfp.alert;

import android.app.Dialog;
import android.content.Context;
import android.text.InputType;
import android.util.Patterns;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.Toast;

import com.google.android.material.button.MaterialButton;
import com.google.firebase.auth.FirebaseAuth;

/**
 * Shared helper for triggering Firebase Auth password reset emails
 * from both Admin login screens and Citizen user account login dialogs.
 */
public final class PasswordResetHelper {

    private PasswordResetHelper() {}

    public static void showResetDialog(Context context, FirebaseAuth auth, String prefilledEmail) {
        if (context == null || auth == null) return;

        float density = context.getResources().getDisplayMetrics().density;
        int padH = Math.round(14 * density);

        EditText etResetEmail = new EditText(context);
        etResetEmail.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS);
        etResetEmail.setHint(context.getString(R.string.reset_pwd_hint));
        etResetEmail.setSingleLine(true);
        etResetEmail.setBackgroundResource(R.drawable.bg_input_modern);
        etResetEmail.setPadding(padH, Math.round(12 * density), padH, Math.round(12 * density));
        etResetEmail.setTextSize(14f);
        etResetEmail.setTextColor(context.getResources().getColor(R.color.text_primary));
        etResetEmail.setHintTextColor(context.getResources().getColor(R.color.text_hint));
        etResetEmail.setLayoutParams(new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                Math.round(48 * density)));
        if (prefilledEmail != null && !prefilledEmail.trim().isEmpty()) {
            etResetEmail.setText(prefilledEmail.trim());
            etResetEmail.setSelection(etResetEmail.getText().length());
        }

        final Dialog[] holder = new Dialog[1];
        holder[0] = RespondoNoticeDialog.create(
                context,
                RespondoNoticeDialog.Style.INFO,
                context.getString(R.string.notice_badge_account),
                context.getString(R.string.reset_pwd_title),
                context.getString(R.string.reset_pwd_msg),
                context.getString(R.string.reset_pwd_send),
                v -> {
                    String email = etResetEmail.getText().toString().trim();
                    if (email.isEmpty() || !Patterns.EMAIL_ADDRESS.matcher(email).matches()) {
                        etResetEmail.setError(context.getString(R.string.reset_pwd_invalid));
                        etResetEmail.requestFocus();
                        return;
                    }

                    MaterialButton btnPrimary = holder[0].findViewById(R.id.btnNoticePrimary);
                    if (btnPrimary != null) {
                        btnPrimary.setEnabled(false);
                        btnPrimary.setText(R.string.reset_pwd_sending);
                    }

                    auth.sendPasswordResetEmail(email)
                            .addOnSuccessListener(unused -> {
                                if (holder[0] != null) holder[0].dismiss();
                                Toast.makeText(
                                        context,
                                        context.getString(R.string.reset_pwd_sent, email),
                                        Toast.LENGTH_LONG
                                ).show();
                            })
                            .addOnFailureListener(e -> {
                                if (btnPrimary != null) {
                                    btnPrimary.setEnabled(true);
                                    btnPrimary.setText(R.string.reset_pwd_send);
                                }
                                String msg = e.getMessage() != null ? e.getMessage() : "Failed to send reset email.";
                                Toast.makeText(context, msg, Toast.LENGTH_LONG).show();
                            });
                },
                context.getString(R.string.btn_cancel),
                null,
                true,
                etResetEmail
        );
        holder[0].show();
    }
}
