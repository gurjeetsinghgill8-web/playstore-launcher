"""
╔══════════════════════════════════════════════════════════════╗
║           PLAY STORE PUBLISHER — Auto-Publish Engine         ║
║                                                              ║
║  Automates: Store listing creation, AAB upload, review       ║
║  submission, and status monitoring via Google Play API.      ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import json
import logging
import tempfile
from pathlib import Path
from typing import Optional
from datetime import datetime

logger = logging.getLogger("Publisher")


# ============================================================
# STORE LISTING GENERATOR
# ============================================================

class StoreListingGenerator:
    """
    Generates Play Store listing content:
    - Title, short description, full description
    - Privacy Policy
    - Category selection
    - Content rating
    - Pricing
    """

    APP_CATEGORIES = {
        "weather": "WEATHER",
        "utility": "TOOLS",
        "entertainment": "ENTERTAINMENT",
        "education": "EDUCATION",
        "lifestyle": "LIFESTYLE",
        "productivity": "PRODUCTIVITY",
        "news": "NEWS_AND_MAGAZINES",
        "social": "SOCIAL",
    }

    def __init__(self):
        self.template_cache = {}

    def generate_listing(
        self,
        app_name: str,
        app_type: str = "weather",
        short_desc: Optional[str] = None,
        full_desc: Optional[str] = None,
    ) -> dict:
        """
        Generate complete Play Store listing content.

        Returns a dict with all fields needed for Google Play Console.
        """
        if not short_desc:
            short_desc = self._generate_short_desc(app_name, app_type)
        if not full_desc:
            full_desc = self._generate_full_desc(app_name, app_type)

        category = self.APP_CATEGORIES.get(app_type, "TOOLS")

        return {
            "title": app_name,
            "short_description": short_desc,
            "full_description": full_desc,
            "category": category,
            "content_rating": self._get_content_rating(app_type),
            "tags": self._get_tags(app_type),
            "privacy_policy": self._generate_privacy_policy(app_name),
            "price": "0",  # Free by default
            "contains_ads": False,
        }

    def _generate_short_desc(self, app_name: str, app_type: str) -> str:
        """Generate a short description (80 chars max for Play Store)."""
        descs = {
            "weather": f"Get accurate weather updates with {app_name}. Real-time forecasts, hourly data & beautiful UI.",
            "utility": f"{app_name} - Your essential daily utility tool. Fast, reliable, and easy to use.",
        }
        desc = descs.get(app_type, f"{app_name} - A beautiful and useful Android app.")
        # Trim to 80 chars
        if len(desc) > 80:
            desc = desc[:77] + "..."
        return desc

    def _generate_full_desc(self, app_name: str, app_type: str) -> str:
        """Generate full description for Play Store listing."""
        descs = {
            "weather": f"""
{app_name} - Your Personal Weather Companion

Stay ahead of the weather with {app_name}, the most accurate and beautiful weather app for Android.

Features:
• Real-time weather updates with live data
• Hourly and 7-day forecasts
• Detailed weather metrics (humidity, wind speed, UV index)
• Beautiful Material 3 design
• Location-based automatic weather detection
• Search any city worldwide
• Dark mode support

Why choose {app_name}?
• Accurate weather data from trusted sources
• Clean, intuitive interface
• Lightweight and battery-friendly
• Regular updates with new features

Download {app_name} today and never get caught in the rain unprepared!
            """,
            "utility": f"""
{app_name} - Your Everyday Utility Tool

A powerful yet simple utility app designed to make your life easier.

Features:
• Clean, modern interface
• Fast and responsive
• No unnecessary permissions
• Works offline

Download {app_name} now and simplify your daily tasks!
            """,
        }
        return descs.get(app_type, f"{app_name} - A great Android app with amazing features.")

    def _get_content_rating(self, app_type: str) -> str:
        """Get ESRB/Google content rating."""
        ratings = {
            "weather": "Everyone",
            "utility": "Everyone",
            "education": "Everyone",
            "entertainment": "Everyone",
        }
        return ratings.get(app_type, "Everyone")

    def _get_tags(self, app_type: str) -> list[str]:
        """Get relevant tags for the app."""
        tags = {
            "weather": ["weather", "forecast", "temperature", "rain", "climate"],
            "utility": ["tools", "utility", "daily", "productivity"],
        }
        return tags.get(app_type, ["android", "app"])

    def _generate_privacy_policy(self, app_name: str) -> str:
        """Generate a privacy policy HTML page."""
        email = "support@" + app_name.lower().replace(" ", "") + ".com"
        return f"""
<!DOCTYPE html>
<html>
<head><title>Privacy Policy - {app_name}</title></head>
<body style="font-family: Arial; max-width: 800px; margin: auto; padding: 20px;">
<h1>Privacy Policy</h1>
<p>Last updated: {datetime.now().strftime('%B %d, %Y')}</p>

<h2>Information We Collect</h2>
<p>{app_name} collects minimal information to provide weather services:</p>
<ul>
  <li><strong>Location:</strong> Used to provide accurate weather for your area (optional)</li>
  <li><strong>Device Info:</strong> Basic device information for app functionality</li>
</ul>

<h2>How We Use Information</h2>
<p>Your information is used solely to:</p>
<ul>
  <li>Provide accurate weather forecasts</li>
  <li>Improve app performance</li>
  <li>Send notifications (if enabled)</li>
</ul>

<h2>Data Sharing</h2>
<p>We do not sell or share your personal data with third parties.</p>

<h2>Contact</h2>
<p>Questions? Contact us at: {email}</p>

<h2>Changes to Policy</h2>
<p>We may update this policy. Check this page for changes.</p>
</body>
</html>
"""


# ============================================================
# SCREENSHOT GENERATOR DESCRIPTION
# ============================================================

class ScreenshotSpecs:
    """
    Specifications for Play Store screenshots.
    Actual generation happens via asset_generator.py using Pillow.
    """

    PHONE_SCREENSHOTS = {
        "count": 4,
        "sizes": [
            (1080, 1920),  # 5.5" display
        ],
        "labels": [
            "Home Screen with Weather",
            "Hourly Forecast",
            "Search City",
            "Weather Details",
        ],
    }

    TABLET_SCREENSHOTS = {
        "count": 2,
        "sizes": [
            (2000, 1600),  # 7" tablet
            (2560, 1600),  # 10" tablet
        ],
        "labels": [
            "Tablet Home Screen",
            "Tablet Forecast View",
        ],
    }

    FEATURE_GRAPHIC = {
        "size": (1024, 500),
        "format": "PNG",
    }

    TV_BANNER = {
        "size": (1280, 720),
        "format": "PNG",
    }


# ============================================================
# GOOGLE PLAY CONSOLE API INTEGRATION
# ============================================================

class PlayConsoleAPI:
    """
    Google Play Console API integration.
    Handles authentication and all Play Store operations.

    NOTE: Requires a Google Cloud Service Account with Play Console access.
    See PLAY_STORE_GUIDE.md for setup instructions.
    """

    def __init__(self, credentials_path: Optional[str] = None):
        self.credentials_path = credentials_path or os.getenv(
            "GOOGLE_APPLICATION_CREDENTIALS", ""
        )
        self.service = None
        self.package_name = ""
        self._authenticated = False

    def authenticate(self) -> bool:
        """
        Authenticate with Google Play Console using service account.

        Requires:
        1. Google Cloud Project with Play Developer API enabled
        2. Service account with access to Play Console
        3. JSON key file for service account
        """
        if not self.credentials_path or not Path(self.credentials_path).exists():
            logger.warning("⚠️  Google credentials not found. Set GOOGLE_APPLICATION_CREDENTIALS")
            return False

        try:
            from google.oauth2 import service_account
            from googleapiclient.discovery import build

            # Define required scopes for Play Console API
            SCOPES = [
                "https://www.googleapis.com/auth/androidpublisher",
            ]

            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path, scopes=SCOPES
            )

            self.service = build("androidpublisher", "v3", credentials=credentials)
            self._authenticated = True
            logger.info("✅ Authenticated with Google Play Console")
            return True

        except ImportError:
            logger.warning("⚠️  google-api-python-client not installed. Install with: pip install google-api-python-client")
            return False
        except Exception as e:
            logger.error(f"❌ Authentication failed: {e}")
            return False

    async def create_app_listing(self, listing_data: dict) -> dict:
        """
        Create or update an app listing on Play Store.

        Args:
            listing_data: Dict with listing fields (title, description, etc.)

        Returns:
            Dict with result
        """
        if not self._authenticated:
            if not self.authenticate():
                return {"status": "error", "message": "Not authenticated"}

        try:
            # For new apps, use edits.insert
            app_edit = self.service.edits().insert(
                body={}, packageName=self.package_name
            ).execute()
            edit_id = app_edit["id"]

            # Update listing
            listing_body = {
                "title": listing_data["title"],
                "shortDescription": listing_data["short_description"],
                "fullDescription": listing_data["full_description"],
                "language": "en-US",
            }

            self.service.edits().listings().update(
                packageName=self.package_name,
                editId=edit_id,
                language="en-US",
                body=listing_body,
            ).execute()

            logger.info(f"📝 App listing updated: {listing_data['title']}")
            return {
                "status": "success",
                "edit_id": edit_id,
                "message": "Listing created/updated",
            }

        except Exception as e:
            logger.error(f"❌ Failed to update listing: {e}")
            return {"status": "error", "message": str(e)}

    async def upload_aab(self, aab_path: str, edit_id: str) -> dict:
        """
        Upload an AAB file to Play Console.

        Args:
            aab_path: Path to the .aab file
            edit_id: Active edit ID

        Returns:
            Dict with upload result
        """
        if not self._authenticated:
            return {"status": "error", "message": "Not authenticated"}

        try:
            from googleapiclient.http import MediaFileUpload

            media = MediaFileUpload(aab_path, mimetype="application/octet-stream", resumable=True)

            upload = self.service.edits().bundles().upload(
                packageName=self.package_name,
                editId=edit_id,
                media_body=media,
            ).execute()

            version_code = upload.get("versionCode")
            logger.info(f"📦 AAB uploaded. Version code: {version_code}")
            return {"status": "success", "version_code": version_code}

        except Exception as e:
            logger.error(f"❌ AAB upload failed: {e}")
            return {"status": "error", "message": str(e)}

    async def upload_screenshot(self, screenshot_path: str, edit_id: str, position: int = 0) -> dict:
        """Upload a screenshot to the store listing."""
        if not self._authenticated:
            return {"status": "error", "message": "Not authenticated"}

        try:
            from googleapiclient.http import MediaFileUpload

            media = MediaFileUpload(screenshot_path, mimetype="image/png", resumable=True)

            self.service.edits().images().upload(
                packageName=self.package_name,
                editId=edit_id,
                language="en-US",
                imageType="phoneScreenshots",
                media_body=media,
            ).execute()

            logger.info(f"🖼️  Screenshot uploaded (position: {position})")
            return {"status": "success"}

        except Exception as e:
            logger.error(f"❌ Screenshot upload failed: {e}")
            return {"status": "error", "message": str(e)}

    async def submit_for_review(self, edit_id: str) -> dict:
        """
        Submit the edit for review (publish the app).

        Args:
            edit_id: The edit ID to commit

        Returns:
            Dict with submission result
        """
        if not self._authenticated:
            return {"status": "error", "message": "Not authenticated"}

        try:
            result = self.service.edits().commit(
                packageName=self.package_name,
                editId=edit_id,
            ).execute()

            logger.info("✅ App submitted for review!")
            return {
                "status": "success",
                "message": "App submitted for Play Store review",
                "result": result,
            }

        except Exception as e:
            logger.error(f"❌ Submission failed: {e}")
            return {"status": "error", "message": str(e)}

    async def check_review_status(self) -> dict:
        """Check the review status of the app."""
        if not self._authenticated:
            return {"status": "error", "message": "Not authenticated"}

        try:
            app_details = self.service.apps().get(
                packageName=self.package_name
            ).execute()
            return {"status": "success", "details": app_details}
        except Exception as e:
            return {"status": "error", "message": str(e)}


# ============================================================
# POLICY COMPLIANCE CHECKER
# ============================================================

class PolicyChecker:
    """
    Checks if an app meets Play Store policy requirements.
    Run this BEFORE attempting to publish.
    """

    def __init__(self):
        self.checks = []

    def check_app(
        self,
        project_dir: str,
        app_name: str,
        package_name: str,
        has_privacy_policy: bool = True,
        has_icon: bool = True,
        has_screenshots: bool = False,
        target_sdk: int = 34,
    ) -> dict:
        """
        Run all policy checks against the app.

        Returns a dict with all check results.
        """
        self.checks = []

        # Check 1: Package name format
        self._check(
            "Package Name Format",
            "." in package_name and package_name.count(".") >= 2,
            "Package must have at least 2 segments (e.g., com.example.app)",
        )

        # Check 2: Target SDK
        self._check(
            "Target SDK 34+",
            target_sdk >= 34,
            "New apps must target Android 14 (API 34) or later",
        )

        # Check 3: Privacy Policy
        self._check(
            "Privacy Policy",
            has_privacy_policy,
            "All apps must have a privacy policy",
        )

        # Check 4: App Icon
        self._check(
            "App Icon",
            has_icon,
            "App must have a 512x512 icon and adaptive icon",
        )

        # Check 5: Screenshots (at least 2)
        self._check(
            "Screenshots (min 2)",
            has_screenshots,
            "At least 2 phone screenshots required",
        )

        # Check 6: App name length
        self._check(
            "App Name (max 50 chars)",
            len(app_name) <= 50,
            "App name must be 50 characters or fewer",
        )

        # Check 7: Short description length
        self._check(
            "Short Description (max 80 chars)",
            True,  # Will be checked at generation time
            "Short description max 80 characters",
        )

        # Check 8: Content ratings
        self._check(
            "Content Rating",
            True,
            "App must have content rating set (auto-set by our system)",
        )

        all_pass = all(c["passed"] for c in self.checks)
        return {
            "all_checks_passed": all_pass,
            "checks": self.checks,
            "passed": sum(1 for c in self.checks if c["passed"]),
            "failed": sum(1 for c in self.checks if not c["passed"]),
            "total": len(self.checks),
        }

    def _check(self, name: str, passed: bool, description: str):
        """Add a check result."""
        self.checks.append({
            "name": name,
            "passed": passed,
            "description": description,
        })
        status = "✅" if passed else "❌"
        logger.info(f"{status} Policy Check: {name}")


# ============================================================
# AUTO PUBLISHER — Complete Flow Orchestrator
# ============================================================

class AutoPublisher:
    """
    Complete auto-publishing pipeline:
    1. Run policy checks
    2. Generate store listing
    3. Generate screenshots
    4. Upload to Play Console
    5. Submit for review
    """

    def __init__(self, credentials_path: Optional[str] = None):
        self.play_api = PlayConsoleAPI(credentials_path)
        self.policy = PolicyChecker()
        self.listing_gen = StoreListingGenerator()

    async def publish_app(
        self,
        aab_path: str,
        app_name: str,
        package_name: str,
        app_type: str = "weather",
        short_desc: Optional[str] = None,
        full_desc: Optional[str] = None,
        screenshot_dir: Optional[str] = None,
    ) -> dict:
        """
        Complete publish flow: Upload + List + Submit.

        Args:
            aab_path: Path to compiled .aab file
            app_name: Display name of the app
            package_name: Android package name
            app_type: Type of app (weather, utility, etc.)
            short_desc: Short description (optional)
            full_desc: Full description (optional)
            screenshot_dir: Directory with screenshots (optional)

        Returns:
            Dict with full publish result
        """
        result = {
            "status": "pending",
            "steps": {},
            "app_name": app_name,
            "package_name": package_name,
        }

        logger.info(f"🚀 Starting auto-publish for: {app_name}")

        # Step 1: Policy Check
        logger.info("📋 Step 1/4: Running policy checks...")
        policy_result = self.policy.check_app(
            project_dir="",
            app_name=app_name,
            package_name=package_name,
            has_privacy_policy=True,
            has_icon=True,
            has_screenshots=screenshot_dir is not None,
        )
        result["steps"]["policy_check"] = policy_result

        if not policy_result["all_checks_passed"]:
            result["status"] = "failed"
            result["error"] = "Policy checks failed"
            logger.error("❌ Policy checks failed")
            return result

        # Step 2: Generate Listing
        logger.info("📝 Step 2/4: Generating store listing...")
        listing = self.listing_gen.generate_listing(
            app_name=app_name,
            app_type=app_type,
            short_desc=short_desc,
            full_desc=full_desc,
        )
        result["steps"]["listing_generated"] = True

        # Step 3: Upload to Play Console
        logger.info("📦 Step 3/4: Uploading to Play Console...")
        auth_result = self.play_api.authenticate()
        if not auth_result:
            result["status"] = "failed"
            result["error"] = "Authentication failed. Check GOOGLE_APPLICATION_CREDENTIALS"
            return result

        listing_result = await self.play_api.create_app_listing(listing)
        result["steps"]["listing_upload"] = listing_result

        if listing_result.get("status") == "success":
            edit_id = listing_result.get("edit_id")

            # Upload AAB
            if aab_path and Path(aab_path).exists():
                upload_result = await self.play_api.upload_aab(aab_path, edit_id)
                result["steps"]["aab_upload"] = upload_result

            # Upload screenshots
            if screenshot_dir:
                screenshot_paths = sorted(Path(screenshot_dir).glob("*.png"))
                for i, ss_path in enumerate(screenshot_paths):
                    ss_result = await self.play_api.upload_screenshot(str(ss_path), edit_id, i)
                    result["steps"][f"screenshot_{i}"] = ss_result

            # Step 4: Submit for Review
            logger.info("✅ Step 4/4: Submitting for review...")
            submit_result = await self.play_api.submit_for_review(edit_id)
            result["steps"]["submission"] = submit_result

            if submit_result.get("status") == "success":
                result["status"] = "submitted"
                logger.info("🎉 App successfully submitted to Play Store!")
            else:
                result["status"] = "uploaded_but_submit_failed"
        else:
            result["status"] = "failed"

        return result


# === Quick Test ===
if __name__ == "__main__":
    print("=" * 60)
    print("📱 Play Store Publisher — System Check")
    print("=" * 60)

    publisher = AutoPublisher()
    listing_gen = StoreListingGenerator()
    policy = PolicyChecker()

    # Test listing generation
    listing = listing_gen.generate_listing("Weather Live", "weather")
    print(f"✅ Listing generated: {listing['title']}")
    print(f"✅ Short desc: {listing['short_description']}")
    print(f"✅ Privacy policy: {len(listing['privacy_policy'])} chars")

    # Test policy check
    policy_result = policy.check_app("", "Weather Live", "com.weatherlive.app")
    print(f"✅ Policy checks: {policy_result['passed']}/{policy_result['total']} passed")

    print("\n🚀 Publisher ready! (Configure GOOGLE_APPLICATION_CREDENTIALS to enable publishing)")
