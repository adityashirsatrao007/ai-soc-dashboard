const API_BASE = '/api/v1';

class ApiClient {
  private token: string | null = null;
  private onUnauthorized: (() => void) | null = null;

  setToken(token: string | null) {
    this.token = token;
    if (token) {
      localStorage.setItem('soc_token', token);
    } else {
      localStorage.removeItem('soc_token');
    }
  }

  getToken(): string | null {
    if (!this.token) {
      this.token = localStorage.getItem('soc_token');
    }
    return this.token;
  }

  setOnUnauthorized(callback: () => void) {
    this.onUnauthorized = callback;
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const token = this.getToken();
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    };

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 30000);

    try {
      const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers,
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (response.status === 401) {
        this.setToken(null);
        if (this.onUnauthorized) {
          this.onUnauthorized();
        }
        throw new Error('Session expired. Please login again.');
      }

      if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Request failed' }));
        throw new Error(error.detail || `HTTP ${response.status}`);
      }

      return response.json();
    } catch (error) {
      clearTimeout(timeoutId);
      if (error instanceof DOMException && error.name === 'AbortError') {
        throw new Error('Request timed out');
      }
      throw error;
    }
  }

  // Auth
  async login(username: string, password: string) {
    const data = await this.request<{ access_token: string; user: any }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    this.setToken(data.access_token);
    return data;
  }

  async getMe() {
    return this.request<any>('/auth/me');
  }

  async register(email: string, username: string, password: string) {
    return this.request<any>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, username, password }),
    });
  }

  // Dashboard
  async getDashboardStats() {
    return this.request<any>('/stats/dashboard');
  }

  // Alerts
  async getAlerts(params?: { status?: string; severity?: string; skip?: number; limit?: number }) {
    const query = new URLSearchParams();
    if (params?.status) query.set('status', params.status);
    if (params?.severity) query.set('severity', params.severity);
    if (params?.skip) query.set('skip', String(params.skip));
    if (params?.limit) query.set('limit', String(params.limit));
    return this.request<any[]>(`/alerts/?${query.toString()}`);
  }

  async getAlert(id: number) {
    return this.request<any>(`/alerts/${id}`);
  }

  async updateAlert(id: number, data: { status?: string; assignee_id?: number }) {
    return this.request<any>(`/alerts/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
  }

  // Logs
  async getLogs(params?: { source_ip?: string; is_suspicious?: boolean; skip?: number; limit?: number }) {
    const query = new URLSearchParams();
    if (params?.source_ip) query.set('source_ip', params.source_ip);
    if (params?.is_suspicious !== undefined) query.set('is_suspicious', String(params.is_suspicious));
    if (params?.skip) query.set('skip', String(params.skip));
    if (params?.limit) query.set('limit', String(params.limit));
    return this.request<any[]>(`/logs/?${query.toString()}`);
  }

  async ingestLogs(logs: any[]) {
    return this.request<any>('/logs/bulk', {
      method: 'POST',
      body: JSON.stringify(logs),
    });
  }

  // Threat Intel
  async searchThreats(query: string, limit: number = 5) {
    return this.request<any>('/threat-intel/search', {
      method: 'POST',
      body: JSON.stringify({ query, limit }),
    });
  }

  async scrapeUrl(url: string) {
    return this.request<any>('/threat-intel/scrape', {
      method: 'POST',
      body: JSON.stringify({ url }),
    });
  }

  async getThreatTrends() {
    return this.request<any>('/threat-intel/trends');
  }

  logout() {
    this.setToken(null);
  }
}

export const api = new ApiClient();
