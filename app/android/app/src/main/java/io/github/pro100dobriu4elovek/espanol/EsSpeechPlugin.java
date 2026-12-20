package io.github.pro100dobriu4elovek.espanol;

import android.Manifest;
import android.content.ComponentName;
import android.content.Intent;
import android.content.pm.ResolveInfo;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.speech.RecognitionListener;
import android.speech.RecognitionService;
import android.speech.RecognitionSupport;
import android.speech.RecognitionSupportCallback;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import androidx.annotation.RequiresApi;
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
 * Службы пробуются по очереди: выбранная в системе, распознавание на устройстве, Google,
 * остальные установленные. Распознаватель создаётся один раз на монолог и пересоздаётся
 * только после сбоя службы. Недослушанная фраза при сбое не теряется: она уходит как final.
 */
@CapacitorPlugin(name = "EsSpeech", permissions = { @Permission(strings = { Manifest.permission.RECORD_AUDIO }, alias = "mic") })
public class EsSpeechPlugin extends Plugin {

    private static final String GOOGLE = "com.google.android.googlequicksearchbox";
    // не служба, а метка: распознаватель на устройстве (Android 12+), работает без интернета
    private static final ComponentName ONDEVICE = new ComponentName("ondevice", "ondevice");
    private final Handler main = new Handler(Looper.getMainLooper());
    private final List<String> langs = new ArrayList<>();
    private final List<ComponentName> candidates = new ArrayList<>();
    private final Runnable listenTask = this::listen;
    private SpeechRecognizer recognizer;
    private boolean active = false;
    private boolean fresh = true;
    private int langIndex = 0;
    private int svcIndex = 0;
    private int fails = 0;
    private String lastPartial = "";
    private SpeechRecognizer offlineSr;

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

    private boolean onDevice() {
        try {
            return Build.VERSION.SDK_INT >= 31 && SpeechRecognizer.isOnDeviceRecognitionAvailable(getContext());
        } catch (Exception e) {
            return false;
        }
    }

    private static Intent langIntent(String lang) {
        Intent i = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
        i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, lang);
        return i;
    }

    private static JSArray arr(List<String> l) {
        JSArray a = new JSArray();
        if (l != null) for (String x : l) a.put(x);
        return a;
    }

    @PluginMethod
    public void info(PluginCall call) {
        JSObject r = new JSObject();
        r.put("available", SpeechRecognizer.isRecognitionAvailable(getContext()));
        r.put("google", googleService() != null);
        r.put("ondevice", onDevice());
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
        // службы по очереди: выбранная в системе, Google, остальные установленные
        candidates.clear();
        candidates.add(null);
        if (onDevice()) candidates.add(ONDEVICE);
        ComponentName g = googleService();
        if (g != null) candidates.add(g);
        for (ComponentName c : services()) if (!candidates.contains(c)) candidates.add(c);
        svcIndex = 0;
        langIndex = 0;
        fails = 0;
        fresh = true;
        active = true;
        restart(0);
        call.resolve();
    }

    @PluginMethod
    public void stop(PluginCall call) {
        active = false;
        main.post(() -> {
            main.removeCallbacks(listenTask);
            if (recognizer != null) recognizer.stopListening();
        });
        call.resolve();
    }

    private String serviceName() {
        ComponentName c = candidates.isEmpty() ? null : candidates.get(svcIndex);
        return c == null ? "default" : c == ONDEVICE ? "ondevice" : c.getPackageName();
    }

    // один распознаватель на весь монолог: пересоздаём только после сбоя службы
    private void listen() {
        if (!active) return;
        try {
            if (fresh || recognizer == null) {
                if (recognizer != null) recognizer.destroy();
                ComponentName c = candidates.get(svcIndex);
                if (c == null) recognizer = SpeechRecognizer.createSpeechRecognizer(getContext());
                else if (c == ONDEVICE && Build.VERSION.SDK_INT >= 31) recognizer = SpeechRecognizer.createOnDeviceSpeechRecognizer(getContext());
                else recognizer = SpeechRecognizer.createSpeechRecognizer(getContext(), c);
                recognizer.setRecognitionListener(listener);
                fresh = false;
            }
            Intent i = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, langs.get(langIndex));
            i.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true);
            i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1);
            i.putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, getContext().getPackageName());
            i.putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 3000);
            i.putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, 3000);
            lastPartial = "";
            recognizer.startListening(i);
        } catch (Exception e) {
            serviceFailed(-1);
        }
    }

    private void restart(long ms) {
        main.removeCallbacks(listenTask);
        main.postDelayed(listenTask, ms);
    }

    // служба сбоит: две повторные попытки с новым распознавателем, потом следующая служба
    private void serviceFailed(int code) {
        fails++;
        fresh = true;
        if (fails <= 2) restart(700);
        else nextService(code);
    }

    private void nextService(int code) {
        if (svcIndex + 1 < candidates.size()) {
            svcIndex++;
            langIndex = 0;
            fails = 0;
            fresh = true;
            JSObject s = new JSObject();
            s.put("state", "switching");
            s.put("code", code);
            s.put("service", serviceName());
            notifyListeners("state", s);
            restart(300);
        } else fail(code);
    }

    private void fail(int code) {
        active = false;
        main.removeCallbacks(listenTask);
        JSObject s = new JSObject();
        s.put("state", "stopped");
        s.put("code", code);
        s.put("service", serviceName());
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
            JSObject s = new JSObject();
            s.put("state", "listening");
            s.put("lang", langs.get(langIndex));
            s.put("service", serviceName());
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
            fails = 0;
            lastPartial = t.trim();
            JSObject o = new JSObject();
            o.put("text", t);
            notifyListeners("partial", o);
        }

        @Override
        public void onResults(Bundle b) {
            fails = 0;
            String t = first(b);
            if ((t == null || t.trim().isEmpty()) && !lastPartial.isEmpty()) t = lastPartial;
            lastPartial = "";
            if (t != null && !t.trim().isEmpty()) {
                JSObject o = new JSObject();
                o.put("text", t);
                notifyListeners("final", o);
            }
            if (active) restart(150);
        }

        @Override
        public void onError(int code) {
            // служба оборвалась посреди фразы: отдаём услышанное, чтобы оно не пропало
            if (!lastPartial.isEmpty()) {
                JSObject o = new JSObject();
                o.put("text", lastPartial);
                notifyListeners("final", o);
                lastPartial = "";
            }
            JSObject e = new JSObject();
            e.put("code", code);
            notifyListeners("error", e);
            if (!active) return;
            switch (code) {
                case SpeechRecognizer.ERROR_NO_MATCH:
                case SpeechRecognizer.ERROR_SPEECH_TIMEOUT:
                    restart(150);
                    break;
                case SpeechRecognizer.ERROR_RECOGNIZER_BUSY:
                    if (recognizer != null) recognizer.cancel();
                    if (++fails <= 4) restart(500);
                    else serviceFailed(code);
                    break;
                case SpeechRecognizer.ERROR_CLIENT:
                case SpeechRecognizer.ERROR_SERVER:
                case 11: // служба распознавания отключилась
                    serviceFailed(code);
                    break;
                case 12: // язык не поддерживается
                case 13: // язык не скачан для работы без интернета
                    if (langIndex + 1 < langs.size()) {
                        langIndex++;
                        restart(150);
                    } else nextService(code);
                    break;
                default:
                    fail(code);
            }
        }

        @Override
        public void onEvent(int eventType, Bundle params) {}
    };

    // Скачан ли испанский для распознавания без интернета (Android 13+)
    @PluginMethod
    public void offline(PluginCall call) {
        final JSObject r = new JSObject();
        if (Build.VERSION.SDK_INT < 33 || !onDevice()) {
            r.put("supported", false);
            call.resolve(r);
            return;
        }
        main.post(() -> {
            if (Build.VERSION.SDK_INT >= 33) checkOffline(call, call.getString("language", "es-ES"), r);
        });
    }

    @RequiresApi(33)
    private void checkOffline(PluginCall call, String lang, JSObject r) {
        try {
            final SpeechRecognizer sr = SpeechRecognizer.createOnDeviceSpeechRecognizer(getContext());
            sr.checkRecognitionSupport(langIntent(lang), getContext().getMainExecutor(), new RecognitionSupportCallback() {
                @Override
                public void onSupportResult(RecognitionSupport s) {
                    r.put("supported", true);
                    r.put("installed", arr(s.getInstalledOnDeviceLanguages()));
                    r.put("pending", arr(s.getPendingOnDeviceLanguages()));
                    r.put("available", arr(s.getSupportedOnDeviceLanguages()));
                    sr.destroy();
                    call.resolve(r);
                }

                @Override
                public void onError(int error) {
                    r.put("supported", true);
                    r.put("error", error);
                    sr.destroy();
                    call.resolve(r);
                }
            });
        } catch (Exception e) {
            r.put("supported", false);
            call.resolve(r);
        }
    }

    // Просит систему скачать язык для распознавания без интернета (Android 13+)
    @PluginMethod
    public void download(PluginCall call) {
        if (Build.VERSION.SDK_INT < 33 || !onDevice()) {
            call.reject("Скачивание языка не поддерживается", "unsupported");
            return;
        }
        main.post(() -> {
            if (Build.VERSION.SDK_INT >= 33) startDownload(call, call.getString("language", "es-ES"));
        });
    }

    @RequiresApi(33)
    private void startDownload(PluginCall call, String lang) {
        try {
            if (offlineSr != null) offlineSr.destroy();
            offlineSr = SpeechRecognizer.createOnDeviceSpeechRecognizer(getContext());
            offlineSr.triggerModelDownload(langIntent(lang));
            call.resolve();
        } catch (Exception e) {
            call.reject(String.valueOf(e.getMessage()), "failed");
        }
    }

    @Override
    protected void handleOnDestroy() {
        active = false;
        if (recognizer != null) recognizer.destroy();
        if (offlineSr != null) offlineSr.destroy();
    }
}
