package ru.iskander.foodidea;

import android.content.Context;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;
import java.security.KeyStore;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import java.nio.charset.StandardCharsets;

public final class Vault {
    public static String run(Context ctx, String op, String id, String value) {
        try {
            String alias = "FoodIdea." + id;
            android.content.SharedPreferences prefs = ctx.getSharedPreferences("sessions",0);
            KeyStore ks = KeyStore.getInstance("AndroidKeyStore");
            ks.load(null);
            if ("clear".equals(op)) {
                if (ks.containsAlias(alias)) ks.deleteEntry(alias);
                return prefs.edit().remove(id).commit() ? "ok" : "";
            }
            if (!ks.containsAlias(alias)) {
                if (!"store".equals(op)) return "";
                KeyGenerator gen = KeyGenerator.getInstance("AES","AndroidKeyStore");
                gen.init(new KeyGenParameterSpec.Builder(alias,
                    KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                    .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                    .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build());
                gen.generateKey();
            }
            SecretKey key = (SecretKey)ks.getKey(alias,null);
            Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
            if ("store".equals(op)) {
                cipher.init(Cipher.ENCRYPT_MODE,key);
                String blob = Base64.encodeToString(cipher.getIV(),2) + "." +
                    Base64.encodeToString(cipher.doFinal(value.getBytes(StandardCharsets.UTF_8)),2);
                return prefs.edit().putString(id,blob).commit() ? "ok" : "";
            }
            String[] parts = prefs.getString(id,"").split("[.]");
            cipher.init(Cipher.DECRYPT_MODE,key,new GCMParameterSpec(128,Base64.decode(parts[0],2)));
            return new String(cipher.doFinal(Base64.decode(parts[1],2)),StandardCharsets.UTF_8);
        } catch (Exception e) { return ""; }
    }
}
