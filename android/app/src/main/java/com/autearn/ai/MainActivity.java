package com.autearn.ai;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;
import android.widget.Toast;
import android.text.InputType;

public class MainActivity extends Activity {
    private static final String PREFS = "autoearn_settings";
    private static final String SERVER = "server_url";
    private WebView web;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        web = new WebView(this);
        setContentView(web);
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);
        web.getSettings().setSafeBrowsingEnabled(true);
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                String scheme = request.getUrl().getScheme();
                return !"https".equalsIgnoreCase(scheme);
            }
        });
        String url = getPreferences(0).getString(SERVER, "");
        if (url.isEmpty()) askForServer();
        else web.loadUrl(url);
    }

    private void askForServer() {
        EditText field = new EditText(this);
        field.setSingleLine(true);
        field.setInputType(InputType.TYPE_TEXT_VARIATION_URI);
        field.setHint("https://your-autoearn-server.example");
        new AlertDialog.Builder(this)
            .setTitle("Connect AutoEarn AI")
            .setMessage("Enter the HTTPS address where your AutoEarn AI server is hosted. The Android app and Windows app will use the same server and data.")
            .setView(field)
            .setCancelable(false)
            .setPositiveButton("Connect", (dialog, which) -> {
                String url = field.getText().toString().trim();
                if (!url.startsWith("https://") || url.length() < 12) {
                    Toast.makeText(this, "Please enter a valid HTTPS address.", Toast.LENGTH_LONG).show();
                    askForServer();
                    return;
                }
                getPreferences(0).edit().putString(SERVER, url).apply();
                web.loadUrl(url);
            })
            .setNeutralButton("Set later", (dialog, which) ->
                Toast.makeText(this, "Set the server address when AutoEarn AI is deployed.", Toast.LENGTH_LONG).show())
            .show();
    }

    @Override public void onBackPressed() {
        if (web != null && web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }
}
