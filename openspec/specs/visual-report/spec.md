# visual-report Specification

## Purpose
Generate a single-file offline HTML dashboard with plotly charts summarizing the engagement analysis.

## Requirements

### Requirement: Self-Contained HTML Generation
The system MUST generate a single self-contained HTML file using plotly with inline JS (include_plotlyjs="inline", NOT "cdn") so the HTML MUST be openable offline.

#### Scenario: Full dataset all charts rendered
- GIVEN a fully populated analysis dataset
- WHEN the report generation is triggered
- THEN a single offline HTML file is produced containing all required charts

### Requirement: Required Charts
The HTML MUST include: RES distribution box plot, engagement by content type bar chart, post frequency time series, hour-of-day heatmap, top-10 authors bar chart, top-20 co-occurring hashtags bar chart, and likes vs comments scatter plot.

#### Scenario: Dataset with only one content type
- GIVEN a dataset where all posts are of type "Photo"
- WHEN the report generates the engagement by content type bar chart
- THEN the chart renders successfully showing only the "Photo" category

### Requirement: Metadata Header
The system SHOULD include a metadata header containing the hashtag analyzed, post count, date range, and generation timestamp.