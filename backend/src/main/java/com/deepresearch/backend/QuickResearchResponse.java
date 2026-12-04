
package com.deepresearch.backend;

import java.util.List;

public class QuickResearchResponse {

    private String research_topic;
    private List<SearchResult> search_results;
    private List<ResearchNote> research_notes;

    public String getResearch_topic() { return research_topic; }
    public void setResearch_topic(String research_topic) { this.research_topic = research_topic; }

    public List<SearchResult> getSearch_results() { return search_results; }
    public void setSearch_results(List<SearchResult> search_results) { this.search_results = search_results; }

    public List<ResearchNote> getResearch_notes() { return research_notes; }
    public void setResearch_notes(List<ResearchNote> research_notes) { this.research_notes = research_notes; }

    public static class SearchResult {
        private String id;
        private String url;
        private String title;
        private double score;
        private String content;
        private String raw_content;

        public String getId() { return id; }
        public void setId(String id) { this.id = id; }

        public String getUrl() { return url; }
        public void setUrl(String url) { this.url = url; }

        public String getTitle() { return title; }
        public void setTitle(String title) { this.title = title; }

        public double getScore() { return score; }
        public void setScore(double score) { this.score = score; }

        public String getContent() { return content; }
        public void setContent(String content) { this.content = content; }

        public String getRaw_content() { return raw_content; }
        public void setRaw_content(String raw_content) { this.raw_content = raw_content; }
    }

    public static class ResearchNote {
        private String query;
        private String summary;
        private List<KeyPoint> key_points;
        private List<String> gaps;
        private List<Source> sources;

        public String getQuery() { return query; }
        public void setQuery(String query) { this.query = query; }

        public String getSummary() { return summary; }
        public void setSummary(String summary) { this.summary = summary; }

        public List<KeyPoint> getKey_points() { return key_points; }
        public void setKey_points(List<KeyPoint> key_points) { this.key_points = key_points; }

        public List<String> getGaps() { return gaps; }
        public void setGaps(List<String> gaps) { this.gaps = gaps; }

        public List<Source> getSources() { return sources; }
        public void setSources(List<Source> sources) { this.sources = sources; }
    }

    public static class KeyPoint {
        private String point;
        private List<String> source_ids;

        public String getPoint() { return point; }
        public void setPoint(String point) { this.point = point; }

        public List<String> getSource_ids() { return source_ids; }
        public void setSource_ids(List<String> source_ids) { this.source_ids = source_ids; }
    }

    public static class Source {
        private String source_id;
        private String title;
        private String url;
        private String content;
        private Double relevance_score;
        private String relevance_reason;

        public String getSource_id() { return source_id; }
        public void setSource_id(String source_id) { this.source_id = source_id; }

        public String getTitle() { return title; }
        public void setTitle(String title) { this.title = title; }

        public String getUrl() { return url; }
        public void setUrl(String url) { this.url = url; }

        public String getContent() { return content; }
        public void setContent(String content) { this.content = content; }

        public Double getRelevance_score() { return relevance_score; }
        public void setRelevance_score(Double relevance_score) { this.relevance_score = relevance_score; }

        public String getRelevance_reason() { return relevance_reason; }
        public void setRelevance_reason(String relevance_reason) { this.relevance_reason = relevance_reason; }
    }
}
