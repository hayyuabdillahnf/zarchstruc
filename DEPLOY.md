# Deploy ZARCHSTRUC Public Preview

Do not change the existing production app or merge to main as part of the preview deployment.

After owner approval and successful release-branch CI:
1. Open https://share.streamlit.io and create a separate app.
2. Select repository `hayyuabdillahnf/zarchstruc`.
3. Select branch `release/v5.0-a-preview`.
4. Set main file path to `preview.py` and Python version to 3.12.
5. Choose an available preview subdomain; do not assume it is available or publish before approval.
6. Deploy and inspect build/runtime logs. Verify version, warning banner, eight categories, theme, gravity example, PDF/XLSX exports and a deliberate invalid input.
7. Record the actual URL and deployed commit; verify the legacy app remains unchanged.

Reference: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

The public preview is for education, not construction. Keep `app.py` as the legacy compatibility entrypoint.
