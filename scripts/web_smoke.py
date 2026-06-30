from __future__ import annotations

from playwright.sync_api import expect, sync_playwright


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("http://127.0.0.1:8000/")
        page.wait_for_load_state("networkidle")

        expect(page.get_by_role("heading", name="AIOS Task")).to_be_visible()
        expect(page.get_by_role("heading", name="Workspace 状态")).to_be_visible()
        expect(page.get_by_role("heading", name="创建任务")).to_be_visible()
        expect(page.get_by_role("heading", name="任务详情")).to_be_visible()

        page.locator("#task-input").fill("分析 ZSTAC-84946，结合 Jenkins console")
        page.get_by_role("button", name="创建任务").click()
        expect(page.locator("#task-status")).to_contain_text("已创建")

        page.get_by_role("button", name="收集证据").click()
        expect(page.locator("#task-status")).to_contain_text("已收集证据")

        page.get_by_role("button", name="生成草稿").click()
        expect(page.locator("#task-status")).to_contain_text("已生成草稿")
        expect(page.locator("#artifact-content")).to_contain_text("# Code Context")

        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
