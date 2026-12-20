package io.github.pro100dobriu4elovek.espanol;

import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        registerPlugin(EsSpeechPlugin.class); // своё распознавание речи для монологов
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
    }
}
