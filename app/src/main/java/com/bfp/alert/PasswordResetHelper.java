package com.bfp.alert;

import android.content.Context;
import android.text.InputType;
import android.util.Patterns;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.Toast;

import androidx.appcompat.app.AlertDialog;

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
        int padH = Math.round(20 * density);
        int padV = Math.round(12 * density);

        LinearLayout container = new LinearLayout(context);
        container.setOrientation(LinearLayout.VERTICAL);
        container.setPadding(padH, padV, padH, 0);

        EditText etResetEmail = new EditText(context);
        etResetEmail.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS);
        etResetEmail.setHint("Enter your registered email");
        etResetEmail.setSingleLine(true);
        if (prefilledEmail != null && !prefilledEmail.trim().isEmpty()) {
            etResetEmail.setText(prefilledEmail.trim());
            etResetEmail.setSelection(etResetEmail.getText().length());
        }
        container.addView(etResetEmail);

        AlertDialog dialog = new AlertDialog.Builder(context)
                .setTitle("Reset Password")
                .setMessage("Enter your account email address and we'll send you a password reset link.")
                .setView(container)
                .setNegativeButton("Cancel", null)
                .setPositiveButton("Send Link", null)
                .create();

        dialog.setOnShowListener(d -> dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v -> {
            String email = etResetEmail.getText().toString().trim();
            if (email.isEmpty() || !Patterns.EMAIL_ADDRESS.matcher(email).matches()) {
                etResetEmail.setError("Please enter a valid email address");
                etResetEmail.requestFocus();
                return;
            }

            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setEnabled(false);
            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setText("Sending...");

            auth.sendPasswordResetEmail(email)
                    .addOnSuccessListener(unused -> {
                        dialog.dismiss();
                        Toast.makeText(
                                context,
                                "Password reset link sent to " + email + ". Check your inbox or spam folder.",
                                Toast.LENGTH_LONG
                        ).show();
                    })
                    .addOnFailureListener(e -> {
                        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setEnabled(true);
                        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setText("Send Link");
                        String msg = e.getMessage() != null ? e.getMessage() : "Failed to send reset email.";
                        Toast.makeText(context, msg, Toast.LENGTH_LONG).show();
                    });
        }));

        dialog.show();
    }
}
