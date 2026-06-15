export type ScoreFeatures = {
  fit_score: number;
  momentum_score: number;
  timing_score: number;
  relationship_score: number;
  data_confidence: number;
  priority_score: number;
  sub_niche: string;
  why_now: string[];
  flags: string[];
};

export type Company = {
  id: string;
  name: string;
  root_domain: string;
  website_url: string;
  category: string;
  vertical: string;
  buyer: string;
  hq_country: string;
  hq_region: string;
  founded_year: number | null;
  employee_count: number | null;
  stage: string;
  description: string;
  source: string;
  mutual_connections: number;
  feature_date: string;
  fit_score: number;
  momentum_score: number;
  timing_score: number;
  relationship_score: number;
  data_confidence: number;
  priority_score: number;
  sub_niche: string;
  why_now: string[];
  flags: string[];
  features: ScoreFeatures;
};

export type Founder = {
  id: string;
  company_id: string;
  name: string;
  title: string;
  linkedin_url: string | null;
  background: string;
  evidence_url: string | null;
};

export type Signal = {
  id: string;
  company_id: string;
  signal_type: string;
  title: string;
  summary: string;
  signal_date: string;
  strength: number;
  source: string;
  evidence_url: string;
};

export type Evidence = {
  id: string;
  company_id: string;
  label: string;
  url: string;
  source: string;
  observed_at: string;
  confidence: number;
};

export type ActivationItem = {
  id: string;
  company_id: string;
  score: number;
  status: string;
  assigned_partner: string;
  reason: string;
  outreach_draft: string;
  founder_brief: string;
  created_at: string;
  updated_at: string;
  name?: string;
  website_url?: string;
  buyer?: string;
  stage?: string;
  sub_niche?: string;
};

export type Feedback = {
  id: string;
  company_id: string;
  action: string;
  note: string;
  actor: string;
  created_at: string;
};

export type CompanyDetail = Company & {
  founders: Founder[];
  signals: Signal[];
  evidence: Evidence[];
  activation: ActivationItem | null;
  feedback: Feedback[];
};

export type PipelineRun = {
  id?: string;
  started_at?: string;
  finished_at?: string;
  status: string;
  source?: string;
  companies_seen?: number;
  companies_loaded?: number;
  signals_loaded?: number;
  message: string;
};
