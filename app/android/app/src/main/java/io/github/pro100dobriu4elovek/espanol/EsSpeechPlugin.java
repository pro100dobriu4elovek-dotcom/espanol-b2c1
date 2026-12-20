package io.github.pro100dobriu4elovek.espanol;

import android.Manifest;
import android.content.ComponentName;
import android.content.Intent;
import android.content.pm.ResolveInfo;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.speech.RecognitionListener;
import android.speech.RecognitionService;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;
import java.util.ArrayList;
import java.util.List;

/**
 * Непрерывное распознавание речи для монологов.
 *
 * Системный распознаватель Android сам останавливается на паузах, поэтому плагин
 * перезапускает его, пока монолог не закончен. Текст и ошибки приходят в страницу
 * событиями: partial (текущая фраза), final (фраза целиком), state (listening/stopped), error.
 * Если на телефоне есть приложение Google, используется его распознаватель, а не
 * распознаватель производителя: он знает испанский и работает одинаково на всех телефонах.
 */
@CapacitorPlugin(name = "EsSpeech", permissions = { @Permission(strings = { Manifest.permission.RECORD_AUDIO }, alias = "mic") })
public class EsSpeechPlugin extends Plugin {

    private static final String GOOGLE = "com.google.android.googlequicksearchbox";
    private final Handler main = new Handler(Looper.getMainLooper());
    private final List<String> langs = new ArrayList<>();
    private SpeechRecognizer recognizer;
    private boolean active = false;
    private int langIndex = 0;
    private int retries = 0;

    private List<ComponentName> services() {
        List<ComponentName> out = new ArrayList<>();
        try {
            List<ResolveInfo> list = getContext().getPackageManager().queryIntentServices(new Intent(RecognitionService.SERVICE_INTERFACE), 0);
            for (ResolveInfo ri : list) {
                if (ri.serviceInfo != null) out.add(new ComponentName(ri.serviceInfo.packageName, ri.serviceInfo.name));
            }
        } catch (Exception ignored) {}
        return out;
    }

    private ComponentName googleService() {
        for (ComponentName c : services()) if (GOOGLE.equals(c.getPackageName())) return c;
        return null;
    }

    @PluginMethod
    public void info(PluginCall call) {
        JSObject r = new JSObject();
        r.put("available", SpeechRecognizer.isRecognitionAvailable(getContext()));
        r.put("google", googleService() != null);
        JSArray names = new JSArray();
        for (ComponentName c : services()) names.put(c.getPackageName());
        r.put("services", names);
        r.put("mic", getPermissionState("mic") == PermissionState.GRANTED);
        call.resolve(r);
    }

    @PluginMethod
    public void start(PluginCall call) {
        if (getPermissionState("mic") != PermissionState.GRANTED) {
            requestPermissionForAlias("mic", call, "micResult");
            return;
        }
        begin(call);
    }

    @PermissionCallback
    private void micResult(PluginCall call) {
        if (getPermissionState("mic") == PermissionState.GRANTED) begin(call);
        else call.reject("Нет разрешения на микрофон", "permission");
    }

    private void begin(PluginCall call) {
        if (!SpeechRecognizer.isRecognitionAvailable(getContext()) && services().isEmpty()) {
            call.reject("На телефоне нет службы распознавания речи", "unavailable");
            return;
        }
        langs.clear();
        langs.add(call.getString("language", "es-ES"));
        for (String l : new String[] { "es-ES", "es-US", "es-MX", "es" }) if (!langs.contains(l)) langs.add(l);
        langIndex = 0;
        retries = 0;
        active = true;
        main.post(this::listen);
        call.resolve();
    }

    @PluginMethod
    public void stop(PluginCall call) {
        active = false;
        main.post(() -> {
            if (recognizer != null) recognizer.stopListening();
        });
        call.resolve();
    }

    private void listen() {
        if (!active) return;
        if (recognizer != null) {
            recognizer.destroy();
            recognizer = null;
        }
        try {
            ComponentName g = googleService();
            recognizer = g != null ? SpeechRecognizer.createSpeechRecognizer(getContext(), g) : SpeechRecognizer.createSpeechRecognizer(getContext());
            recognizer.setRecognitionListener(listener);
            Intent i = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, langs.get(langIndex));
            i.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true);
            i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1);
            i.putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, getContext().getPackageName());
            i.putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 3000);
            i.putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, 3000);
            recognizer.startListening(i);
        } catch (Exception e) {
            fail(-1);
        }
    }

    private void restart(long ms) {
        main.postDelayed(this::listen, ms);
    }

    private void fail(int code) {
        active = false;
        JSObject s = new JSObject();
        s.put("state", "stopped");
        s.put("code", code);
        notifyListeners("state", s);
    }

    private static String first(Bundle b) {
        if (b == null) return null;
        ArrayList<String> m = b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
        return m == null || m.isEmpty() ? null : m.get(0);
    }

    private final RecognitionListener listener = new RecognitionListener() {
        @Override
        public void onReadyForSpeech(Bundle params) {
            retries = 0;
            JSObject s = new JSObject();
            s.put("state", "listening");
            s.put("lang", langs.get(langIndex));
            s.put("google", googleService() != null);
            notifyListeners("state", s);
        }

        @Override
        public void onBeginningOfSpeech() {}

        @Override
        public void onRmsChanged(float rmsdB) {}

        @Override
        public void onBufferReceived(byte[] buffer) {}

        @Override
        public void onEndOfSpeech() {}

        @Override
        public void onPartialResults(Bundle b) {
            String t = first(b);
            if (t == null || t.trim().isEmpty()) return;
            JSObject o = new JSObject();
            o.put("text", t);
            notifyListeners("partial", o);
        }

        @Override
        public void onResults(Bundle b) {
            String t = first(b);
            if (t != null && !t.trim().isEmpty()) {
                JSObject o = new JSObject();
                o.put("text", t);
                notifyListeners("final", o);
            }
            if (active) restart(0);
        }

        @Override
        public void onError(int code) {
            JSObject e = new JSObject();
            e.put("code", code);
            notifyListeners("error", e);
            if (!active) return;
            switch (code) {
                case SpeechRecognizer.ERROR_NO_MATCH:
                case SpeechRecognizer.ERROR_SPEECH_TIMEOUT:
                    restart(0);
                    break;
                case SpeechRecognizer.ERROR_RECOGNIZER_BUSY:
                case SpeechRecognizer.ERROR_CLIENT:
                    if (retries++ < 5) restart(400);
                    else fail(code);
                    break;
                case 12: // язык не поддерживается
                case 13: // язык не скачан для работы без интернета
                    if (langIndex + 1 < langs.size()) {
                        langIndex++;
                        restart(0);
                    } else fail(code);
                    break;
                default:
                    fail(code);
            }
        }

        @Override
        public void onEvent(int eventType, Bundle params) {}
    };

    @Override
    protected void handleOnDestroy() {
        active = false;
        if (recognizer != null) recognizer.destroy();
    }
}
