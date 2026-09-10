import { useState } from 'react';
import { Search, Shield, ExternalLink, Globe, Loader2 } from 'lucide-react';
import { api } from '@/utils/api';

interface ThreatResult {
  title?: string;
  url?: string;
  description?: string;
}

export function ThreatIntelPanel() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<ThreatResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [scrapedContent, setScrapedContent] = useState<string | null>(null);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    setScrapedContent(null);
    try {
      const data = await api.searchThreats(query, 5);
      setResults(data.data || []);
      if (data.error) {
        setError(data.error);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Search failed');
    } finally {
      setLoading(false);
    }
  };

  const handleScrape = async (url: string) => {
    if (!url) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.scrapeUrl(url);
      if (data.success) {
        setScrapedContent(JSON.stringify(data.data, null, 2).substring(0, 2000));
      } else {
        setError(data.error || 'Scrape failed');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Scrape failed');
    } finally {
      setLoading(false);
    }
  };

  const quickSearches = [
    'ransomware attacks 2026',
    'latest CVE vulnerabilities',
    'APT threat actors',
    'phishing campaign trends',
    'AI cybersecurity threats',
  ];

  return (
    <div className="card space-y-4">
      <div className="flex items-center gap-2 mb-2">
        <Shield className="w-5 h-5 text-soc-accent" />
        <h3 className="text-lg font-semibold">Threat Intelligence</h3>
        <span className="text-xs bg-green-500/20 text-green-400 px-2 py-0.5 rounded-full flex items-center gap-1">
          <Globe className="w-3 h-3" /> Live via Firecrawl
        </span>
      </div>

      {/* Search */}
      <div className="flex gap-2">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
          placeholder="Search threats, CVEs, actors..."
          className="input-field flex-1"
        />
        <button onClick={handleSearch} disabled={loading} className="btn-primary flex items-center gap-2">
          {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
          Search
        </button>
      </div>

      {/* Quick Searches */}
      <div className="flex flex-wrap gap-2">
        {quickSearches.map((q) => (
          <button
            key={q}
            onClick={() => { setQuery(q); }}
            className="text-xs bg-soc-bg text-gray-400 hover:text-soc-accent px-2 py-1 rounded transition-colors"
          >
            {q}
          </button>
        ))}
      </div>

      {/* Error */}
      {error && (
        <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3 text-sm text-red-400">
          {error}
        </div>
      )}

      {/* Results */}
      {results.length > 0 && (
        <div className="space-y-2 max-h-64 overflow-auto">
          {results.map((r, i) => (
            <div key={i} className="p-3 bg-soc-bg rounded-lg hover:bg-soc-bg/80 transition-colors group">
              <div className="flex items-start justify-between gap-2">
                <div className="flex-1 min-w-0">
                  {r.url ? (
                    <a
                      href={r.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center gap-1 text-soc-accent hover:underline text-sm font-medium"
                    >
                      {r.title || 'Untitled'}
                      <ExternalLink className="w-3 h-3 shrink-0" />
                    </a>
                  ) : (
                    <p className="text-sm font-medium">{r.title}</p>
                  )}
                  <p className="text-xs text-gray-500 mt-1 line-clamp-2">{r.description}</p>
                </div>
                {r.url && (
                  <button
                    onClick={() => handleScrape(r.url!)}
                    disabled={loading}
                    className="text-xs bg-soc-accent/10 text-soc-accent px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    Scrape
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Scraped Content */}
      {scrapedContent && (
        <div className="mt-4">
          <p className="text-xs text-gray-400 mb-2">Scraped Content:</p>
          <pre className="bg-soc-bg rounded-lg p-3 text-xs text-gray-300 overflow-auto max-h-48 font-mono whitespace-pre-wrap">
            {scrapedContent}
          </pre>
        </div>
      )}

      {results.length === 0 && !loading && !error && (
        <p className="text-center text-gray-600 text-sm py-4">
          Search for threats, vulnerabilities, or threat actors using Firecrawl
        </p>
      )}
    </div>
  );
}
