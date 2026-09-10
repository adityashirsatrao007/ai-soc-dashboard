export interface User {
  id: number;
  email: string;
  username: string;
  user_type: string;
  is_active: boolean;
  created_at: string;
}

export interface Alert {
  id: number;
  title: string;
  description: string;
  severity: 'critical' | 'high' | 'medium' | 'low' | 'info';
  status: 'open' | 'investigating' | 'resolved' | 'false_positive';
  source_ip: string | null;
  source_country: string | null;
  source_city: string | null;
  source_lat: number | null;
  source_lon: number | null;
  destination_ip: string | null;
  threat_type: string;
  risk_score: number;
  evidence: string | null;
  recommendation: string | null;
  assignee_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface LogEntry {
  id: number;
  timestamp: string;
  source_ip: string;
  destination_ip: string | null;
  source_port: number | null;
  destination_port: number | null;
  protocol: string | null;
  event_type: string;
  message: string;
  severity: string;
  is_suspicious: boolean;
  threat_score: number;
}

export interface DashboardStats {
  total_alerts: number;
  critical_alerts: number;
  high_alerts: number;
  medium_alerts: number;
  low_alerts: number;
  open_alerts: number;
  investigating_alerts: number;
  resolved_alerts: number;
  total_logs_processed: number;
  threats_blocked: number;
  avg_response_time_minutes: number;
  alerts_trend: Array<{ date: string; count: number }>;
  severity_distribution: Record<string, number>;
  top_threat_types: Array<{ type: string; count: number }>;
  top_source_countries: Array<{ country: string; count: number }>;
}

export interface Token {
  access_token: string;
  token_type: string;
  user: User;
}
