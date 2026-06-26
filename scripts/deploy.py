#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║           DEPLOYMENT SCRIPT — One-Click Deploy              ║
║                                                              ║
║  Full automation: Generate → Build → Publish → Monitor       ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import asyncio
import argparse
from pathlib import Path
from datetime import datetime

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app_generator import AndroidAppGenerator
from backend.build_pipeline import BuildPipeline
from backend.publisher import AutoPublisher, PolicyChecker
from backend.asset_generator import AssetPackageGenerator


class Deployer:
    """
    One-click complete deployment:
    1. Generate app
    2. Generate assets
    3. Build
    4. Publish
    """

    def __init__(self):
        self.generator = AndroidAppGenerator()
        self.builder = BuildPipeline()
        self.publisher = AutoPublisher()
        self.assets = AssetPackageGenerator()
        self.policy = PolicyChecker()

    async def deploy(
        self,
        app_name: str,
        package_name: str,
        app_type: str = "weather",
        build_type: str = "release",
        publish: bool = True,
    ):
        """Run complete deployment pipeline."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = app_name.replace(" ", "_").lower()
        base_dir = f"builds/{safe_name}_{timestamp}"

        print(f"\n{'='*60}")
        print(f"🚀 One-Click Deploy: {app_name}")
        print(f"{'='*60}\n")

        # Step 1: Generate App
        print(f"[1/5] 📱 Generating app...")
        project_path = self.generator.generate_weather_app(
            app_name=app_name,
            package_name=package_name,
            output_dir=base_dir,
        )
        print(f"   ✅ App generated: {project_path}")

        # Step 2: Generate Assets
        print(f"\n[2/5] 🎨 Generating assets...")
        asset_results = self.assets.generate_all(
            app_name=app_name,
            theme="weather",
            tagline="Your Daily Weather Companion",
        )
        print(f"   ✅ Assets: {asset_results['total_files']} files generated")

        # Step 3: Policy Check
        print(f"\n[3/5] 📋 Running policy checks...")
        policy_result = self.policy.check_app(
            project_dir=project_path,
            app_name=app_name,
            package_name=package_name,
            has_privacy_policy=True,
            has_icon=True,
            has_screenshots=True,
        )
        print(f"   ✅ Policy: {policy_result['passed']}/{policy_result['total']} checks passed")

        if not policy_result["all_checks_passed"]:
            print(f"   ❌ Policy checks failed!")
            for check in policy_result["checks"]:
                if not check["passed"]:
                    print(f"      - {check['name']}: {check['description']}")
            return {"status": "failed", "reason": "policy_checks"}

        # Step 4: Build
        print(f"\n[4/5] 🏗️  Building app...")
        build_result = self.builder.build_app(
            project_dir=project_path,
            app_name=app_name,
            build_type=build_type,
        )
        print(f"   ✅ Build: {build_result['status']}")

        if build_result["status"] != "success":
            print(f"   ❌ Build failed!")
            print(f"   Error: {build_result.get('message', 'Unknown')}")
            return build_result

        # Step 5: Publish (optional)
        if publish:
            print(f"\n[5/5] 📤 Publishing to Play Store...")
            aab_path = ""
            for output in build_result.get("outputs", []):
                if output.endswith(".aab"):
                    aab_path = output
                    break

            publish_result = await self.publisher.publish_app(
                aab_path=aab_path,
                app_name=app_name,
                package_name=package_name,
                app_type=app_type,
                screenshot_dir="assets/screenshots",
            )
            print(f"   ✅ Publish: {publish_result['status']}")

            if publish_result["status"] == "submitted":
                print(f"\n{'='*60}")
                print(f"🎉 {app_name} is now submitted to Play Store!")
                print(f"📱 Package: {package_name}")
                print(f"⏱️  Review typically takes 24-48 hours")
                print(f"{'='*60}")

            return publish_result
        else:
            print(f"\n{'='*60}")
            print(f"✅ App built successfully! (Not published)")
            print(f"📁 Output: {build_result.get('output_dir', 'N/A')}")
            print(f"📦 AAB available for manual upload")
            print(f"{'='*60}")

            return build_result


def main():
    parser = argparse.ArgumentParser(description="PlayStore Launcher — One-Click Deploy")
    parser.add_argument("--name", required=True, help="App display name")
    parser.add_argument("--package", required=True, help="Android package name")
    parser.add_argument("--type", default="weather", choices=["weather", "utility", "web"],
                       help="App type")
    parser.add_argument("--build", default="release", choices=["debug", "release"],
                       help="Build type")
    parser.add_argument("--no-publish", action="store_true",
                       help="Build but don't publish")
    parser.add_argument("--env-file", default=".env",
                       help="Path to .env file")

    args = parser.parse_args()

    # Load .env file
    env_path = Path(args.env_file)
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ[key.strip()] = value.strip()

    # Run deploy
    deployer = Deployer()
    asyncio.run(deployer.deploy(
        app_name=args.name,
        package_name=args.package,
        app_type=args.type,
        build_type=args.build,
        publish=not args.no_publish,
    ))


if __name__ == "__main__":
    main()
