# 🔧 PlayStore Launcher — Troubleshooting Guide

## Common Issues & Solutions

---

### Issue 1: App Not Publishing to Play Store

**Symptoms:**
- Upload fails
- Authentication error
- "Package name already exists"

**Solutions:**
1. ✓ Check `GOOGLE_APPLICATION_CREDENTIALS` path in `.env`
2. ✓ Verify service account has "Release" permission in Play Console
3. ✓ Make sure package name is unique (com.yourname.appname)
4. ✓ Run policy checker first:
   ```python
   from backend.publisher import PolicyChecker
   checker = PolicyChecker()
   result = checker.check_app("", "My App", "com.myapp")
   print(result)
   ```

---

### Issue 2: Gradle Build Fails

**Symptoms:**
- "BUILD FAILED" in console
- Missing SDK components
- Gradle download stuck

**Solutions:**
1. ✓ Set `ANDROID_SDK_PATH` in `.env` to correct SDK location
2. ✓ Install required SDK components:
   ```bash
   sdkmanager "platforms;android-34" "build-tools;34.0.0"
   ```
3. ✓ Check Java version (JDK 17 required): `java -version`
4. ✓ Run `./gradlew clean` then `./gradlew assembleDebug`
5. ✓ Check internet connection for Gradle downloads

---

### Issue 3: App Rejected by Play Store

**Common Rejection Reasons:**

| Rejection | Solution |
|-----------|----------|
| Duplicate Content | Change app name, colors, features |
| Broken App | Check API keys, test on real device |
| Privacy Policy Missing | Our system generates one, host it online |
| Low Quality | Use our Material 3 template |
| Insufficient Screenshots | Generate minimum 4 screenshots |
| Wrong Category | Select "Weather" not "News" |

---

### Issue 4: Weather API Not Working

**Symptoms:**
- App shows no data
- "Failed to load weather" error
- Blank screen

**Solutions:**
1. ✓ Get a free API key from https://openweathermap.org/api
2. ✓ Add key to `.env`: `OPENWEATHERMAP_API_KEY=your_key`
3. ✓ Wait 2-3 hours after registration (API key activation delay)
4. ✓ Check network permission in AndroidManifest.xml

---

### Issue 5: Harness/AI Not Responding

**Symptoms:**
- Streamlit dashboard stuck
- LLM not generating code
- Timeout errors

**Solutions:**
1. ✓ Check API key in `.env`
2. ✓ Test with simple prompt
3. ✓ Check quota limits (Gemini free tier: 60 requests/minute)
4. ✓ Restart the dashboard: `streamlit run app.py`
5. ✓ Check internet connection

---

### Issue 6: Keystore/Signing Errors

**Symptoms:**
- "jks not found"
- "Key alias does not exist"
- APK not signed

**Solutions:**
1. ✓ Generate new keystore:
   ```python
   from backend.build_pipeline import KeystoreManager
   km = KeystoreManager()
   result = km.generate_keystore()
   print(result)
   ```
2. ✓ Update `.env` with correct keystore values

---

### Quick Diagnostics

```bash
# Check Python environment
python --version
pip list | grep -E "streamlit|supabase|Pillow|google"

# Check Android SDK
echo $ANDROID_HOME
ls $ANDROID_HOME/build-tools/

# Check Java
java -version

# Check project structure
ls -la backend/
```

---

### Still Stuck?

Run the system in debug mode:
```bash
APP_DEBUG=true streamlit run app.py
```

Or contact support with the logs from `app.log`.
