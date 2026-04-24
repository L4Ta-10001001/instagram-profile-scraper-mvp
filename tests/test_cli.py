"""Unit tests for CLI commands — uses typer CliRunner, no Instagram connection needed."""
from typer.testing import CliRunner
from web_scrapper.cli import app

runner = CliRunner()


class TestScrapeCommand:
    def test_missing_hashtag_exits_nonzero(self):
        """scrape without --hashtag must exit with non-zero code."""
        result = runner.invoke(app, ["scrape"])
        assert result.exit_code != 0

    def test_help_shows_hashtag_option(self):
        result = runner.invoke(app, ["scrape", "--help"])
        assert result.exit_code == 0
        assert "hashtag" in result.output.lower()

    def test_help_shows_amount_option(self):
        result = runner.invoke(app, ["scrape", "--help"])
        assert "amount" in result.output.lower()


class TestAnalyzeCommand:
    def test_missing_input_exits_1(self, tmp_path):
        """analyze with non-existent file must exit with code 1."""
        nonexistent = tmp_path / "missing.jsonl"
        result = runner.invoke(app, ["analyze", "--input", str(nonexistent)])
        assert result.exit_code == 1

    def test_non_jsonl_extension_exits_1(self, tmp_path):
        """analyze with a .csv file (wrong extension) must exit with code 1."""
        wrong_ext = tmp_path / "data.csv"
        wrong_ext.write_text("pk,shortcode\n1,abc")
        result = runner.invoke(app, ["analyze", "--input", str(wrong_ext)])
        assert result.exit_code == 1

    def test_help_shows_input_option(self):
        result = runner.invoke(app, ["analyze", "--help"])
        assert result.exit_code == 0
        assert "input" in result.output.lower()


class TestReportCommand:
    def test_missing_input_exits_1(self, tmp_path):
        """report with non-existent file must exit with code 1."""
        nonexistent = tmp_path / "missing.csv"
        result = runner.invoke(app, ["report", "--input", str(nonexistent)])
        assert result.exit_code == 1

    def test_help_shows_input_option(self):
        result = runner.invoke(app, ["report", "--help"])
        assert result.exit_code == 0
        assert "input" in result.output.lower()


class TestRunCommand:
    def test_missing_hashtag_exits_nonzero(self):
        """run without --hashtag must fail."""
        result = runner.invoke(app, ["run"])
        assert result.exit_code != 0

    def test_help_shows_hashtag_option(self):
        result = runner.invoke(app, ["run", "--help"])
        assert result.exit_code == 0
        assert "hashtag" in result.output.lower()

    def test_help_shows_amount_option(self):
        result = runner.invoke(app, ["run", "--help"])
        assert "amount" in result.output.lower()
