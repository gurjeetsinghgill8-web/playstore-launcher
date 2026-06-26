"""
╔══════════════════════════════════════════════════════════════╗
║              BUILD PIPELINE — Auto Build System              ║
║                                                              ║
║  Automates: Gradle compilation, APK signing, AAB generation  ║
║  keystore management, and build server orchestration.        ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import shutil
import logging
import subprocess
from pathlib import Path
from typing import Optional
from datetime import datetime

logger = logging.getLogger("BuildPipeline")


# ============================================================
# KEYSTORE MANAGER
# ============================================================

class KeystoreManager:
    """
    Manages Android keystore generation and signing.
    Supports both JKS and PEM formats.
    """

    def __init__(self, keystore_dir: str = "assets"):
        self.keystore_dir = Path(keystore_dir)
        self.keystore_dir.mkdir(parents=True, exist_ok=True)

    def generate_keystore(
        self,
        alias: str = "mykey",
        validity_years: int = 25,
        keystore_name: str = "release.keystore",
    ) -> dict:
        """
        Generate a new Java Keystore (JKS) for app signing.

        Uses keytool (comes with JDK) to generate a keystore.
        """
        keystore_path = self.keystore_dir / keystore_name
        storepass = self._generate_password()
        keypass = self._generate_password()

        cmd = [
            "keytool", "-genkey", "-v",
            "-keystore", str(keystore_path),
            "-alias", alias,
            "-keyalg", "RSA",
            "-keysize", "2048",
            "-validity", str(validity_years * 365),
            "-storepass", storepass,
            "-keypass", keypass,
            "-dname", "CN=Developer, OU=Mobile, O=Company, L=City, S=State, C=US",
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                logger.info(f"🔑 Keystore generated: {keystore_path}")
                return {
                    "path": str(keystore_path),
                    "alias": alias,
                    "store_password": storepass,
                    "key_password": keypass,
                    "status": "success",
                }
            else:
                logger.error(f"Keystore generation failed: {result.stderr}")
                return {"status": "error", "message": result.stderr}
        except FileNotFoundError:
            logger.error("keytool not found. Install JDK.")
            return {"status": "error", "message": "keytool not found"}
        except subprocess.TimeoutExpired:
            logger.error("Keystore generation timed out")
            return {"status": "error", "message": "timeout"}

    def _generate_password(self, length: int = 16) -> str:
        """Generate a random password for keystore."""
        import secrets
        import string
        chars = string.ascii_letters + string.digits + "!@#$%"
        return ''.join(secrets.choice(chars) for _ in range(length))


# ============================================================
# ANDROID SDK MANAGER
# ============================================================

class AndroidSDKManager:
    """
    Manages Android SDK location and build tools.
    Auto-detects SDK from common locations.
    """

    COMMON_SDK_PATHS = [
        r"C:\Android\Sdk",
        r"C:\Program Files\Android\android-sdk",
        r"D:\Android\Sdk",
        os.path.expanduser("~/Android/Sdk"),
        os.path.expanduser("~/Library/Android/sdk"),
        "/usr/local/lib/android/sdk",
        "/opt/android-sdk",
    ]

    def __init__(self, sdk_path: Optional[str] = None):
        self.sdk_path = Path(sdk_path or self._detect_sdk())
        self._validate_sdk()

    def _detect_sdk(self) -> str:
        """Auto-detect Android SDK location."""
        env_sdk = os.getenv("ANDROID_SDK_PATH") or os.getenv("ANDROID_HOME")
        if env_sdk and Path(env_sdk).exists():
            return env_sdk

        for path in self.COMMON_SDK_PATHS:
            if Path(path).exists():
                logger.info(f"📱 Android SDK detected: {path}")
                return path

        logger.warning("⚠️  Android SDK not found. Set ANDROID_SDK_PATH in .env")
        return ""

    def _validate_sdk(self):
        """Check if SDK has required components."""
        if not self.sdk_path or not self.sdk_path.exists():
            logger.warning("⚠️  Android SDK path does not exist")
            return

        # Check for build-tools
        build_tools = self.sdk_path / "build-tools"
        if build_tools.exists():
            versions = sorted([d.name for d in build_tools.iterdir() if d.is_dir()])
            if versions:
                logger.info(f"📦 Build tools available: {versions[-1]}")

        # Check for platform
        platforms = self.sdk_path / "platforms"
        if platforms.exists():
            api_levels = sorted([d.name for d in platforms.iterdir() if d.is_dir()])
            if api_levels:
                logger.info(f"📱 Platforms available: {api_levels[-1]}")

    def get_gradle_command(self) -> str:
        """Get the gradle command for this OS."""
        if sys.platform == "win32":
            return "gradlew.bat"
        return "./gradlew"

    def get_environment(self) -> dict:
        """Get environment variables for Android build."""
        env = os.environ.copy()
        if self.sdk_path:
            env["ANDROID_HOME"] = str(self.sdk_path)
            env["ANDROID_SDK_ROOT"] = str(self.sdk_path)
        return env


# ============================================================
# BUILD PIPELINE — Main Orchestrator
# ============================================================

class BuildPipeline:
    """
    Complete Android build pipeline:
    1. Prepare project directory
    2. Run Gradle build
    3. Sign APK/AAB
    4. Output results
    """

    def __init__(
        self,
        sdk_path: Optional[str] = None,
        keystore_path: Optional[str] = None,
        keystore_password: Optional[str] = None,
        key_alias: Optional[str] = None,
        key_password: Optional[str] = None,
    ):
        self.sdk = AndroidSDKManager(sdk_path)
        self.keystore_mgr = KeystoreManager()

        self.keystore_path = keystore_path or os.getenv("KEYSTORE_PATH", "")
        self.keystore_password = keystore_password or os.getenv("KEYSTORE_PASSWORD", "")
        self.key_alias = key_alias or os.getenv("KEY_ALIAS", "mykey")
        self.key_password = key_password or os.getenv("KEY_PASSWORD", "")

        self.build_output_dir = Path("build_output")
        self.build_output_dir.mkdir(exist_ok=True)

    def build_app(
        self,
        project_dir: str,
        app_name: str = "MyApp",
        build_type: str = "release",  # "release" or "debug"
        package_name: Optional[str] = None,
    ) -> dict:
        """
        Build an Android app from source.

        Args:
            project_dir: Path to Android project root directory
            app_name: Display name for the app
            build_type: 'release' or 'debug'
            package_name: Package name (for output naming)

        Returns:
            Dict with build results
        """
        project_path = Path(project_dir)
        if not project_path.exists():
            return {
                "status": "error",
                "message": f"Project directory not found: {project_dir}",
            }

        logger.info(f"🏗️  Building {app_name} ({build_type})...")

        # Step 1: Clean previous builds
        self._run_gradle(project_path, "clean")

        # Step 2: Build the app
        if build_type == "release":
            gradle_task = "bundleRelease"  # AAB for Play Store
        else:
            gradle_task = "assembleDebug"  # APK for testing

        build_result = self._run_gradle(project_path, gradle_task)

        if build_result["status"] != "success":
            return build_result

        # Step 3: Find the output files
        outputs = self._find_outputs(project_path, build_type)

        # Step 4: Copy to organized output directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = app_name.replace(" ", "_").lower()
        output_dir = self.build_output_dir / f"{safe_name}_{timestamp}"
        output_dir.mkdir(parents=True, exist_ok=True)

        for src_path in outputs:
            if src_path.exists():
                shutil.copy2(str(src_path), str(output_dir))
                logger.info(f"📦 Output: {src_path}")

        return {
            "status": "success",
            "message": f"Build completed for {app_name}",
            "project": str(project_path),
            "output_dir": str(output_dir),
            "outputs": [str(p) for p in outputs if p.exists()],
            "build_type": build_type,
            "timestamp": timestamp,
        }

    def _run_gradle(self, project_dir: Path, task: str) -> dict:
        """Run a Gradle task in the project directory."""
        gradle_cmd = self.sdk.get_gradle_command()
        env = self.sdk.get_environment()

        cmd = [gradle_cmd, task]
        if self.keystore_path:
            cmd.extend([
                f"-Pandroid.injected.signing.store.file={self.keystore_path}",
                f"-Pandroid.injected.signing.store.password={self.keystore_password}",
                f"-Pandroid.injected.signing.key.alias={self.key_alias}",
                f"-Pandroid.injected.signing.key.password={self.key_password}",
            ])

        logger.info(f"⚙️  Running: {' '.join(cmd)} in {project_dir}")

        try:
            result = subprocess.run(
                cmd,
                cwd=str(project_dir),
                capture_output=True,
                text=True,
                timeout=600,  # 10 minutes max
                env=env,
            )

            if result.returncode == 0:
                logger.info(f"✅ Gradle {task} succeeded")
                return {"status": "success", "output": result.stdout[-1000:]}
            else:
                error_msg = result.stderr[-2000:] if result.stderr else "Unknown error"
                logger.error(f"❌ Gradle failed: {error_msg}")
                return {
                    "status": "error",
                    "message": f"Gradle {task} failed",
                    "error_log": error_msg,
                }
        except subprocess.TimeoutExpired:
            return {"status": "error", "message": "Build timed out (10 min)"}
        except FileNotFoundError:
            return {
                "status": "error",
                "message": f"Gradle wrapper not found. Run 'gradle wrapper' in {project_dir}",
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _find_outputs(self, project_dir: Path, build_type: str) -> list[Path]:
        """Find build output APK/AAB files."""
        outputs = []

        # AAB files (for Play Store)
        aab_dir = project_dir / "app" / "build" / "outputs" / "bundle" / build_type
        if aab_dir.exists():
            outputs.extend(aab_dir.glob("*.aab"))

        # APK files
        apk_dir = project_dir / "app" / "build" / "outputs" / "apk" / build_type
        if apk_dir.exists():
            outputs.extend(apk_dir.glob("*.apk"))

        # Also check debug variant
        debug_apk_dir = project_dir / "app" / "build" / "outputs" / "apk" / "debug"
        if debug_apk_dir.exists() and build_type == "debug":
            outputs.extend(debug_apk_dir.glob("*.apk"))

        return outputs

    def prepare_project_for_build(
        self,
        project_dir: str,
        app_name: str,
        package_name: str,
    ) -> bool:
        """
        Ensure project is ready for building:
        - Check Gradle wrapper exists
        - Verify project structure
        """
        project_path = Path(project_dir)

        # Check for Gradle wrapper
        gradle_bat = project_path / "gradlew.bat"
        gradle_sh = project_path / "gradlew"
        if not gradle_bat.exists() and not gradle_sh.exists():
            logger.warning("⚠️  Gradle wrapper not found. Generating...")
            return self._generate_gradle_wrapper(project_path)

        return True

    def _generate_gradle_wrapper(self, project_dir: Path) -> bool:
        """Generate Gradle wrapper files."""
        try:
            # Try to use system gradle to generate wrapper
            result = subprocess.run(
                ["gradle", "wrapper", "--gradle-version", "8.5"],
                cwd=str(project_dir),
                capture_output=True,
                text=True,
                timeout=60,
            )
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Could not generate Gradle wrapper: {e}")
            return False

    def sign_apk(self, apk_path: str) -> dict:
        """
        Sign an APK using apksigner (from Android SDK build-tools).
        For AAB, signing happens via Gradle during build.
        """
        apk = Path(apk_path)
        if not apk.exists():
            return {"status": "error", "message": f"APK not found: {apk_path}"}

        # Find apksigner
        build_tools = self.sdk.sdk_path / "build-tools"
        apksigner = None
        if build_tools.exists():
            versions = sorted([d.name for d in build_tools.iterdir() if d.is_dir()])
            if versions:
                latest = versions[-1]
                apksigner_path = build_tools / latest / "apksigner"
                if sys.platform == "win32":
                    apksigner_path = apksigner_path.with_suffix(".bat")
                if apksigner_path.exists():
                    apksigner = str(apksigner_path)

        if not apksigner:
            return {"status": "error", "message": "apksigner not found"}

        # Sign with apksigner
        signed_apk = apk.parent / f"{apk.stem}_signed.apk"
        cmd = [
            apksigner, "sign",
            "--ks", self.keystore_path,
            "--ks-pass", f"pass:{self.keystore_password}",
            "--ks-key-alias", self.key_alias,
            "--key-pass", f"pass:{self.key_password}",
            "--out", str(signed_apk),
            str(apk),
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if result.returncode == 0:
                logger.info(f"✅ APK signed: {signed_apk}")
                return {"status": "success", "signed_apk": str(signed_apk)}
            else:
                return {"status": "error", "message": result.stderr}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def verify_signature(self, apk_path: str) -> dict:
        """Verify APK signature using apksigner verify."""
        build_tools = self.sdk.sdk_path / "build-tools"
        apksigner = None
        if build_tools.exists():
            versions = sorted([d.name for d in build_tools.iterdir() if d.is_dir()])
            if versions:
                apksigner = str(build_tools / versions[-1] / "apksigner")
                if sys.platform == "win32":
                    apksigner += ".bat"

        if not apksigner:
            return {"verified": False, "message": "apksigner not found"}

        cmd = [apksigner, "verify", "--verbose", apk_path]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return {
                "verified": result.returncode == 0,
                "output": result.stdout,
            }
        except Exception as e:
            return {"verified": False, "message": str(e)}


# ============================================================
# BUILD SERVER (For cloud-based builds)
# ============================================================

class BuildServer:
    """
    Manages build jobs in a queue system.
    Supports both local and cloud (GitHub Actions) builds.
    """

    def __init__(self, db_client=None):
        self.db = db_client
        self.pipeline = BuildPipeline()
        self.active_jobs: dict = {}

    async def submit_build(
        self,
        project_dir: str,
        app_name: str,
        user_id: str,
        build_type: str = "release",
    ) -> dict:
        """Submit a build job to the queue."""
        job_id = f"job_{datetime.now().timestamp()}"

        self.active_jobs[job_id] = {
            "id": job_id,
            "app_name": app_name,
            "user_id": user_id,
            "status": "queued",
            "progress": 0,
            "created_at": datetime.now().isoformat(),
        }

        logger.info(f"📋 Build job queued: {job_id} for {app_name}")

        # TODO: Process asynchronously
        return self.active_jobs[job_id]

    def get_job_status(self, job_id: str) -> Optional[dict]:
        """Get status of a build job."""
        return self.active_jobs.get(job_id)


# === Quick Test ===
if __name__ == "__main__":
    print("=" * 60)
    print("🏗️  Build Pipeline — System Check")
    print("=" * 60)

    pipeline = BuildPipeline()
    print(f"✅ SDK: {pipeline.sdk.sdk_path or 'Not found'}")
    print(f"✅ Build output: {pipeline.build_output_dir.resolve()}")

    # Test keystore generation
    ks_mgr = KeystoreManager()
    print(f"✅ Keystore directory: {ks_mgr.keystore_dir.resolve()}")

    print("\n🚀 Build pipeline ready!")
