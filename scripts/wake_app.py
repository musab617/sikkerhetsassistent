from playwright.sync_api import expect, sync_playwright

URL = "https://svindelsjekk.streamlit.app"

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page()
    page.goto(URL, timeout=60_000)

    vekk = page.get_by_role("button", name="Yes, get this app back up!")
    knapp = page.frame_locator("iframe").first.get_by_role("button", name="Sjekk e-posten")
    expect(vekk.or_(page.locator("iframe").first)).to_be_visible(timeout=60_000)

    if vekk.is_visible():
        print("Appen sov, vekker den")
        vekk.click()

    expect(knapp).to_be_visible(timeout=180_000)
    print("Appen er oppe")
    browser.close()
