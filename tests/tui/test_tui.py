"""Tests for TUI actions, models, and widgets."""

from unittest.mock import MagicMock, patch

import pyperclip
import pytest
from textual.widgets import Static

from olink.core.targets import OriginTarget, SnykTarget, Target
from olink.tui.actions import copy_to_clipboard, open_in_browser
from olink.tui.app import OlinkTUI, launch_tui
from olink.tui.models import TargetItem, build_all_targets, build_available_targets
from olink.tui.widgets import SearchInput, StatusBar, TargetListWidget, TargetRow

# Pinned targets sort first; keep the developer's real pins out of the list.
pytestmark = pytest.mark.usefixtures("isolated_config_dir")


class TestCopyToClipboard:
    """Tests for copy_to_clipboard action."""

    def test_copy_success(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(pyperclip, "copy", lambda text: None)
        assert copy_to_clipboard("https://example.com") is True

    def test_copy_failure_returns_false(self, monkeypatch: pytest.MonkeyPatch) -> None:
        def failing_copy(text: str) -> None:
            msg = "no clipboard"
            raise pyperclip.PyperclipException(msg)

        monkeypatch.setattr(pyperclip, "copy", failing_copy)
        assert copy_to_clipboard("https://example.com") is False


class TestBuildTargets:
    """Tests for target list building."""

    def test_build_all_targets_returns_all_registered(self) -> None:
        from olink.core.catalog import REGISTRY

        items = build_all_targets()
        assert len(items) == len(REGISTRY)
        names = {item.name for item in items}
        assert "origin" in names
        assert "pypi" in names

    def test_build_available_targets_pyproject(self, temp_pyproject: str) -> None:
        items = build_available_targets(temp_pyproject)
        names = {item.name for item in items}
        assert "pypi" in names
        assert "origin" not in names

    def test_build_available_targets_git_repo(self, temp_git_repo: str) -> None:
        items = build_available_targets(temp_git_repo)
        names = {item.name for item in items}
        assert "origin" in names
        assert "issues" in names

    def test_build_available_targets_empty_dir(self, temp_dir: str) -> None:
        items = build_available_targets(temp_dir)
        assert items == []

    def test_build_available_multi_ecosystem_expanded(self, temp_multi_ecosystem: str) -> None:
        items = build_available_targets(temp_multi_ecosystem)
        names = {item.name for item in items}
        # Multi-ecosystem targets should be expanded with ecosystem suffixes
        has_suffix = any(":" in name for name in names)
        assert has_suffix


class _DummyTarget(Target):
    """Minimal Target subclass for testing."""

    name = "dummy"
    description = "dummy"

    def get_url(self, cwd: str) -> str:
        return "https://example.com"


def _item(name: str, description: str) -> TargetItem:
    return TargetItem(name=name, description=description, target_cls=_DummyTarget)


def _make_items() -> list[TargetItem]:
    """Create a fixed set of TargetItems for filter tests."""
    return [
        _item("pypi", "Open the PyPI page"),
        _item("npm", "Open the npm page"),
        _item("origin", "Open the remote origin URL"),
        _item("issues", "Open the issues page"),
        _item("pypistats", "Open the PyPI Stats page"),
    ]


class TestSearchFiltering:
    """Tests for the _filter_items search logic."""

    @pytest.fixture
    def tui(self) -> OlinkTUI:
        items = _make_items()
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
        ):
            return OlinkTUI(cwd="/tmp")

    def test_empty_query_returns_all(self, tui: OlinkTUI) -> None:
        result = tui._filter_items("")
        assert len(result) == 5

    def test_filter_by_name(self, tui: OlinkTUI) -> None:
        result = tui._filter_items("pypi")
        names = {item.name for item in result}
        assert "pypi" in names
        assert "pypistats" in names
        assert "npm" not in names

    def test_filter_by_description(self, tui: OlinkTUI) -> None:
        result = tui._filter_items("remote")
        assert len(result) == 1
        assert result[0].name == "origin"

    def test_filter_case_insensitive(self, tui: OlinkTUI) -> None:
        result_lower = tui._filter_items("pypi")
        result_upper = tui._filter_items("PYPI")
        result_mixed = tui._filter_items("PyPi")
        assert len(result_lower) == len(result_upper) == len(result_mixed)

    def test_filter_no_matches(self, tui: OlinkTUI) -> None:
        result = tui._filter_items("zzzzzzz")
        assert result == []

    def test_filter_matches_description_keyword(self, tui: OlinkTUI) -> None:
        result = tui._filter_items("Stats")
        assert len(result) == 1
        assert result[0].name == "pypistats"


def _status_text(status: StatusBar) -> str:
    """Render the StatusBar's content to a plain string for assertions."""
    rendered = status.render()
    plain = getattr(rendered, "plain", None)
    return plain if isinstance(plain, str) else str(rendered)


def _selected(target_list: TargetListWidget) -> TargetItem:
    """Return the highlighted item, asserting one is selected (narrows Optional)."""
    item = target_list.get_selected_item()
    assert item is not None
    return item


class TestOpenInBrowser:
    """Tests for open_in_browser action."""

    def test_open_in_browser_invokes_webbrowser(self, monkeypatch: pytest.MonkeyPatch) -> None:
        called = {}

        def fake_open(url: str) -> bool:
            called["url"] = url
            return True

        monkeypatch.setattr("olink.tui.actions.webbrowser.open", fake_open)
        result = open_in_browser("https://example.com")
        assert result is True
        assert called["url"] == "https://example.com"


class TestStatusBarRendering:
    """Tests for StatusBar message formatting and color state."""

    @pytest.mark.asyncio
    async def test_status_update_shows_mode_and_count(self) -> None:
        items = _make_items()
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
        ):
            app = OlinkTUI(cwd="/tmp")
        async with app.run_test() as pilot:
            await pilot.pause()
            status = app.query_one(StatusBar)
            text = _status_text(status)
            assert "Available" in text
            assert "5/5" in text

    @pytest.mark.asyncio
    async def test_set_error_changes_color(self) -> None:
        items = _make_items()
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
        ):
            app = OlinkTUI(cwd="/tmp")
        async with app.run_test() as pilot:
            await pilot.pause()
            status = app.query_one(StatusBar)
            status.set_error("boom")
            assert "boom" in _status_text(status)
            color = status.styles.color
            assert color is not None
            # "Red-like": red channel dominates green and blue. Avoids
            # coupling the test to a specific theme RGB.
            assert color.r > color.g
            assert color.r > color.b


class TestTargetListRendering:
    """Tests for TargetListWidget rendering and selection."""

    @pytest.mark.asyncio
    async def test_list_renders_all_items(self) -> None:
        items = _make_items()
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
        ):
            app = OlinkTUI(cwd="/tmp")
        async with app.run_test() as pilot:
            await pilot.pause()
            target_list = app.query_one(TargetListWidget)
            rows = list(target_list.query(TargetRow))
            assert len(rows) == 5
            assert {r.item.name for r in rows} == {"pypi", "npm", "origin", "issues", "pypistats"}

    @pytest.mark.asyncio
    async def test_get_selected_item_returns_highlighted(self) -> None:
        items = _make_items()
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
        ):
            app = OlinkTUI(cwd="/tmp")
        async with app.run_test() as pilot:
            await pilot.pause()
            target_list = app.query_one(TargetListWidget)
            target_list.index = 0
            await pilot.pause()
            selected = target_list.get_selected_item()
            assert selected is not None
            assert selected.name == "pypi"


class TestActionHandlers:
    """Tests for action_open_target / action_copy_target via Pilot."""

    @pytest.mark.asyncio
    async def test_action_open_target_calls_open_in_browser(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        items = _make_items()
        opened: list[str] = []
        monkeypatch.setattr("olink.tui.app.open_in_browser", lambda url: opened.append(url) or True)
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
        ):
            app = OlinkTUI(cwd="/tmp")
        async with app.run_test() as pilot:
            await pilot.pause()
            target_list = app.query_one(TargetListWidget)
            target_list.index = 0
            await pilot.pause()
            app.action_open_target()
            await pilot.pause()
            assert opened == ["https://example.com"]
            status_text = _status_text(app.query_one(StatusBar))
            assert "Opened" in status_text

    @pytest.mark.asyncio
    async def test_action_copy_target_uses_clipboard(self, monkeypatch: pytest.MonkeyPatch) -> None:
        items = _make_items()
        copied: list[str] = []
        monkeypatch.setattr(
            "olink.tui.app.copy_to_clipboard", lambda url: copied.append(url) or True
        )
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
        ):
            app = OlinkTUI(cwd="/tmp")
        async with app.run_test() as pilot:
            await pilot.pause()
            target_list = app.query_one(TargetListWidget)
            target_list.index = 0
            await pilot.pause()
            app.action_copy_target()
            await pilot.pause()
            assert copied == ["https://example.com"]
            assert "Copied" in _status_text(app.query_one(StatusBar))

    @pytest.mark.asyncio
    async def test_action_copy_failure_sets_error(self, monkeypatch: pytest.MonkeyPatch) -> None:
        items = _make_items()
        monkeypatch.setattr("olink.tui.app.copy_to_clipboard", lambda url: False)
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
        ):
            app = OlinkTUI(cwd="/tmp")
        async with app.run_test() as pilot:
            await pilot.pause()
            target_list = app.query_one(TargetListWidget)
            target_list.index = 0
            await pilot.pause()
            app.action_copy_target()
            await pilot.pause()
            text = _status_text(app.query_one(StatusBar))
            assert "Clipboard not available" in text

    @pytest.mark.asyncio
    async def test_toggle_mode_switches_view(self) -> None:
        items_avail = [_item("npm", "npm only")]
        items_all = _make_items()
        with (
            patch("olink.tui.app.build_all_targets", return_value=items_all),
            patch("olink.tui.app.build_available_targets", return_value=items_avail),
        ):
            app = OlinkTUI(cwd="/tmp")
        async with app.run_test() as pilot:
            await pilot.pause()
            assert app.state.mode == "available"
            app.action_toggle_mode()
            await pilot.pause()
            assert app.state.mode == "all"
            rows = list(app.query_one(TargetListWidget).query(TargetRow))
            assert len(rows) == 5

    @pytest.mark.asyncio
    async def test_search_flow_filters_then_cancels(self) -> None:
        items = _make_items()
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
        ):
            app = OlinkTUI(cwd="/tmp")
        async with app.run_test() as pilot:
            await pilot.pause()
            app.action_start_search()
            await pilot.pause()
            search = app.query_one(SearchInput)
            assert search.display is True
            search.value = "pypi"
            await pilot.pause()
            rows = list(app.query_one(TargetListWidget).query(TargetRow))
            assert {r.item.name for r in rows} == {"pypi", "pypistats"}
            app.action_cancel_search()
            await pilot.pause()
            assert search.display is False
            assert app.searching is False


class TestPinningInTUI:
    """Tests for pin loading, ordering, marker, and the p toggle."""

    def _app(self, pinned: list[str]) -> OlinkTUI:
        items = _make_items()
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
            patch("olink.tui.app.load_pins", return_value=pinned),
        ):
            return OlinkTUI(cwd="/tmp")

    @staticmethod
    def _row_text(row: TargetRow) -> str:
        rendered = row.query_one(Static).render()
        return getattr(rendered, "plain", str(rendered))

    @pytest.mark.asyncio
    async def test_pinned_target_renders_first(self) -> None:
        app = self._app(["origin"])
        async with app.run_test() as pilot:
            await pilot.pause()
            rows = list(app.query_one(TargetListWidget).query(TargetRow))
            assert rows[0].item.name == "origin"
            assert rows[0].item.pinned is True
            # The pinned row renders with a leading ★ marker; others do not.
            assert self._row_text(rows[0]).startswith("★ origin")
            unpinned = next(r for r in rows if not r.item.pinned)
            assert not self._row_text(unpinned).startswith("★")

    @pytest.mark.asyncio
    async def test_p_key_pins_selected_and_persists(self) -> None:
        app = self._app([])
        with patch("olink.tui.app.save_pins") as save:
            async with app.run_test() as pilot:
                await pilot.pause()
                target_list = app.query_one(TargetListWidget)
                target_list.index = 0  # "pypi" is first in _make_items()
                await pilot.pause()
                selected = target_list.get_selected_item()
                assert selected is not None
                await pilot.press("p")
                await pilot.pause()
                assert app.pinned == ["pypi"]
                save.assert_called_once_with(["pypi"])

    @pytest.mark.asyncio
    async def test_p_key_unpins_selected_and_persists(self) -> None:
        app = self._app(["pypi"])
        with patch("olink.tui.app.save_pins") as save:
            async with app.run_test() as pilot:
                await pilot.pause()
                target_list = app.query_one(TargetListWidget)
                target_list.index = 0  # "pypi" is pinned → floats to top
                await pilot.pause()
                assert _selected(target_list).name == "pypi"
                await pilot.press("p")
                await pilot.pause()
                assert app.pinned == []
                save.assert_called_once_with([])
                # Selection follows the target as it drops back into the list.
                selected = _selected(target_list)
                assert selected.name == "pypi"
                assert selected.pinned is False

    @pytest.mark.asyncio
    async def test_p_key_keeps_selection_on_same_target(self) -> None:
        app = self._app([])
        with patch("olink.tui.app.save_pins"):
            async with app.run_test() as pilot:
                await pilot.pause()
                target_list = app.query_one(TargetListWidget)
                # Select "issues" (not first), then pin it.
                names = [r.item.name for r in target_list.query(TargetRow)]
                target_list.index = names.index("issues")
                await pilot.pause()
                await pilot.press("p")
                await pilot.pause()
                assert _selected(target_list).name == "issues"

    @pytest.mark.asyncio
    async def test_save_failure_shows_error_but_toggles_memory(self) -> None:
        app = self._app([])
        with patch("olink.tui.app.save_pins", side_effect=OSError("read-only")):
            async with app.run_test() as pilot:
                await pilot.pause()
                target_list = app.query_one(TargetListWidget)
                target_list.index = 0
                await pilot.pause()
                name = _selected(target_list).name
                await pilot.press("p")
                await pilot.pause()
                assert name in app.pinned
                status = _status_text(app.query_one(StatusBar))
                assert "Could not save pins" in status

    @pytest.mark.asyncio
    async def test_unpin_save_failure_removes_in_memory(self) -> None:
        app = self._app(["pypi"])
        with patch("olink.tui.app.save_pins", side_effect=OSError("read-only")):
            async with app.run_test() as pilot:
                await pilot.pause()
                target_list = app.query_one(TargetListWidget)
                target_list.index = 0  # "pypi" is pinned → floats to top
                await pilot.pause()
                assert _selected(target_list).name == "pypi"
                await pilot.press("p")
                await pilot.pause()
                assert "pypi" not in app.pinned
                status = _status_text(app.query_one(StatusBar))
                assert "Could not save pins" in status

    @pytest.mark.asyncio
    async def test_pin_shows_success_status(self) -> None:
        app = self._app([])
        with patch("olink.tui.app.save_pins"):
            async with app.run_test() as pilot:
                await pilot.pause()
                target_list = app.query_one(TargetListWidget)
                target_list.index = 0  # "pypi"
                await pilot.pause()
                await pilot.press("p")
                await pilot.pause()
                status = _status_text(app.query_one(StatusBar))
                assert "Pinned pypi" in status

    @pytest.mark.asyncio
    async def test_pin_preserves_active_search_filter(self) -> None:
        app = self._app([])
        with patch("olink.tui.app.save_pins"):
            async with app.run_test() as pilot:
                await pilot.pause()
                await pilot.press("slash")  # open search
                await pilot.pause()
                app.query_one(SearchInput).value = "pypi"
                await pilot.pause()
                await pilot.press("enter")  # submit; filter stays applied
                await pilot.pause()
                target_list = app.query_one(TargetListWidget)
                before = {r.item.name for r in target_list.query(TargetRow)}
                assert before == {"pypi", "pypistats"}
                target_list.index = 0
                await pilot.pause()
                await pilot.press("p")
                await pilot.pause()
                after = {r.item.name for r in target_list.query(TargetRow)}
                assert after == {"pypi", "pypistats"}


class TestTargetItemGetUrl:
    """Tests for TargetItem.get_url ecosystem dispatch."""

    def test_multi_ecosystem_item_uses_ecosystem(self, temp_pyproject: str) -> None:
        """An item carrying an ecosystem instantiates the multi-ecosystem target with it."""
        item = TargetItem(name="snyk", description="Snyk", target_cls=SnykTarget, ecosystem="pypi")
        assert item.get_url(temp_pyproject) == "https://snyk.io/advisor/python/test-project"


class TestWidgetSelectionEdge:
    """Edge behavior of TargetListWidget.get_selected_item."""

    @pytest.mark.asyncio
    async def test_get_selected_item_none_when_empty(self) -> None:
        with (
            patch("olink.tui.app.build_all_targets", return_value=[]),
            patch("olink.tui.app.build_available_targets", return_value=[]),
        ):
            app = OlinkTUI(cwd="/tmp")
        async with app.run_test() as pilot:
            await pilot.pause()
            target_list = app.query_one(TargetListWidget)
            assert target_list.get_selected_item() is None


class TestTUIControlFlowEdges:
    """Cover early-return guards and rarely-hit branches in OlinkTUI."""

    def _app(self, items: list[TargetItem], cwd: str = "/tmp") -> OlinkTUI:
        with (
            patch("olink.tui.app.build_all_targets", return_value=items),
            patch("olink.tui.app.build_available_targets", return_value=items),
        ):
            return OlinkTUI(cwd=cwd)

    @pytest.mark.asyncio
    async def test_start_search_twice_is_noop(self) -> None:
        app = self._app(_make_items())
        async with app.run_test() as pilot:
            await pilot.pause()
            app.action_start_search()
            await pilot.pause()
            assert app.searching is True
            # Second call must return early without side effects.
            app.action_start_search()
            await pilot.pause()
            assert app.searching is True

    @pytest.mark.asyncio
    async def test_cancel_search_when_not_searching_is_noop(self) -> None:
        app = self._app(_make_items())
        async with app.run_test() as pilot:
            await pilot.pause()
            assert app.searching is False
            app.action_cancel_search()  # must return early
            await pilot.pause()
            assert app.searching is False

    @pytest.mark.asyncio
    async def test_clearing_search_query_restores_status(self) -> None:
        app = self._app(_make_items())
        async with app.run_test() as pilot:
            await pilot.pause()
            app.action_start_search()
            await pilot.pause()
            search = app.query_one(SearchInput)
            search.value = "pypi"
            await pilot.pause()
            # Emptying the query takes the else branch: status is refreshed with count.
            search.value = ""
            await pilot.pause()
            text = _status_text(app.query_one(StatusBar))
            assert "5/5" in text

    @pytest.mark.asyncio
    async def test_input_submitted_when_not_searching_is_noop(self) -> None:
        app = self._app(_make_items())
        async with app.run_test() as pilot:
            await pilot.pause()
            # searching is False; submitting must early-return without touching the list.
            # The event object is unused on that early-return path.
            app.on_input_submitted(MagicMock())
            await pilot.pause()
            rows = list(app.query_one(TargetListWidget).query(TargetRow))
            assert len(rows) == 5

    @pytest.mark.asyncio
    async def test_action_open_with_no_selection_is_noop(self) -> None:
        opened: list[str] = []
        app = self._app([])  # empty list -> nothing selected
        with patch("olink.tui.app.open_in_browser", lambda url: opened.append(url) or True):
            async with app.run_test() as pilot:
                await pilot.pause()
                app.action_open_target()
                await pilot.pause()
                assert opened == []

    @pytest.mark.asyncio
    async def test_action_on_selected_reports_olink_error(self, temp_dir: str) -> None:
        """A target whose get_url raises OlinkError surfaces as an error in the status bar."""
        items = [TargetItem(name="origin", description="Origin", target_cls=OriginTarget)]
        # temp_dir is not a git repo, so OriginTarget.get_url raises NotGitRepoError.
        app = self._app(items, cwd=temp_dir)
        async with app.run_test() as pilot:
            await pilot.pause()
            app.query_one(TargetListWidget).index = 0
            await pilot.pause()
            app.action_open_target()
            await pilot.pause()
            text = _status_text(app.query_one(StatusBar))
            assert "✗" in text  # error marker

    @pytest.mark.asyncio
    async def test_action_on_selected_unknown_action_is_noop(self) -> None:
        opened: list[str] = []
        app = self._app(_make_items())
        with patch("olink.tui.app.open_in_browser", lambda url: opened.append(url) or True):
            async with app.run_test() as pilot:
                await pilot.pause()
                app.query_one(TargetListWidget).index = 0
                await pilot.pause()
                # Neither "open" nor "copy": guard falls through without acting.
                app._action_on_selected("bogus")
                await pilot.pause()
                assert opened == []

    @pytest.mark.asyncio
    async def test_toggle_pin_with_no_selection_is_noop(self) -> None:
        app = self._app([])
        with patch("olink.tui.app.save_pins") as save:
            async with app.run_test() as pilot:
                await pilot.pause()
                app.action_toggle_pin()
                await pilot.pause()
                save.assert_not_called()

    @pytest.mark.asyncio
    async def test_reselect_missing_name_does_not_crash(self) -> None:
        app = self._app(_make_items())
        async with app.run_test() as pilot:
            await pilot.pause()
            target_list = app.query_one(TargetListWidget)
            before = target_list.index
            # Name absent from every row: loop scans all and exits without reselecting.
            app._reselect("no-such-target")
            await pilot.pause()
            assert target_list.index == before


class TestLaunchTUI:
    """Tests for the launch_tui entry point."""

    def test_launch_tui_constructs_and_runs(
        self, monkeypatch: pytest.MonkeyPatch, temp_dir: str
    ) -> None:
        ran: list[bool] = []
        monkeypatch.setattr(OlinkTUI, "run", lambda self: ran.append(True))
        launch_tui(temp_dir)
        assert ran == [True]


class TestOrderByPins:
    """Tests for order_by_pins pinned-first ordering."""

    def test_pins_float_to_top_in_pin_order(self) -> None:
        from olink.tui.models import order_by_pins

        items = _make_items()  # names: pypi, npm, origin, issues, pypistats
        ordered = order_by_pins(items, ["origin", "pypi"])
        assert [i.name for i in ordered[:2]] == ["origin", "pypi"]

    def test_pinned_flag_is_set(self) -> None:
        from olink.tui.models import order_by_pins

        items = _make_items()
        ordered = order_by_pins(items, ["origin"])
        by_name = {i.name: i.pinned for i in ordered}
        assert by_name["origin"] is True
        assert by_name["npm"] is False

    def test_rest_keeps_original_order(self) -> None:
        from olink.tui.models import order_by_pins

        items = _make_items()
        original_rest = [i.name for i in items if i.name != "origin"]
        ordered = order_by_pins(items, ["origin"])
        assert [i.name for i in ordered[1:]] == original_rest

    def test_absent_pins_are_ignored(self) -> None:
        from olink.tui.models import order_by_pins

        items = _make_items()  # no "crates" here
        ordered = order_by_pins(items, ["crates", "npm"])
        assert ordered[0].name == "npm"
        assert len(ordered) == len(items)

    def test_empty_pins_returns_same_names_unpinned(self) -> None:
        from olink.tui.models import order_by_pins

        items = _make_items()
        ordered = order_by_pins(items, [])
        assert [i.name for i in ordered] == [i.name for i in items]
        assert all(i.pinned is False for i in ordered)

    def test_reordering_same_list_resets_flags(self) -> None:
        from olink.tui.models import order_by_pins

        items = _make_items()
        order_by_pins(items, ["origin"])
        ordered = order_by_pins(items, ["npm"])
        by_name = {i.name: i.pinned for i in ordered}
        assert by_name["npm"] is True
        assert by_name["origin"] is False
        assert ordered[0].name == "npm"
