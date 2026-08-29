/**
 * PrimerScope - TypeScript Type Definitions
 */

export type CompatibilityClassification =
  | "high_compatibility"
  | "compatible_with_caution"
  | "low_compatibility"
  | "no_candidate"
  | "inconclusive";

export interface MismatchItem {
  primer_position_5to3: number;
  target_position: number;
  distance_from_3prime: number;
  primer_base: string;
  target_base: string;
}

export interface BindingSite {
  oligo_name: string;
  oligo_type: "forward_primer" | "reverse_primer" | "probe";
  start_pos: number;
  end_pos: number;
  strand: "+" | "-";
  primer_seq_5to3: string;
  target_subseq_5to3: string;
  mismatch_count: number;
  mismatches: MismatchItem[];
  three_prime_mismatches_5bp: number;
  three_prime_mismatches_3bp: number;
  three_prime_mismatches_1bp: number;
  alignment_lines: string[];
}

export interface AmpliconCandidate {
  start_pos: number;
  end_pos: number;
  length: number;
  amplicon_sequence: string;
  forward_binding: BindingSite;
  reverse_binding: BindingSite;
  probe_binding?: BindingSite | null;
  is_specific: boolean;
}

export interface SequenceResultItem {
  seq_id: string;
  description: string;
  length: number;
  classification: CompatibilityClassification;
  classification_display: string;
  reasons: string[];
  reason_codes: string[];
  primary_amplicon?: AmpliconCandidate | null;
  all_candidates_count: number;
  forward_binding_count: number;
  reverse_binding_count: number;
  warnings: string[];
  invalid_chars: Array<{ position: number; character: string; message: string }>;
}

export interface OligoProperties {
  sequence: string;
  length: number;
  gc_content: number;
  basic_tm: number;
  salt_adjusted_tm: number;
  gc_clamp: {
    gc_count: number;
    status: "optimal" | "caution" | "warning";
    message: string;
  };
  homopolymer_warnings: string[];
  evaluation_status: "optimal" | "caution" | "warning";
  evaluation_reasons: string[];
}

export interface PrimerInfo {
  raw_sequence: string;
  normalized_sequence: string;
  properties: OligoProperties;
  warnings: string[];
}

export interface AnalysisSummary {
  total_sequences: number;
  candidates_count: number;
  perfect_match_count: number;
  three_prime_mismatch_count: number;
  overall_classification: CompatibilityClassification;
  overall_display: string;
  classification_counts: Record<CompatibilityClassification, number>;
  amplicon_length_range: [number, number];
  key_points: string[];
  disclaimer: string;
}

export interface ValidateResponse {
  success: boolean;
  job_id?: string;
  job_name?: string;
  project_id?: string;
  saved_at?: string;
  error_type?: string;
  errors?: Record<string, any>;
  metadata: {
    algorithm_version: string;
    analyzed_at: string;
    parameters: {
      min_amplicon_size: number;
      max_amplicon_size: number;
      max_mismatches: number;
      max_3prime_mismatches: number;
      na_conc_mM: number;
      primer_conc_nM: number;
    };
  };
  primers: {
    forward: PrimerInfo;
    reverse: PrimerInfo;
    probe?: PrimerInfo | null;
  };
  summary: AnalysisSummary;
  sequence_results: SequenceResultItem[];
}

export interface ValidateRequestPayload {
  forward_primer: string;
  reverse_primer: string;
  probe?: string;
  target_input: string;
  min_amplicon_size?: number;
  max_amplicon_size?: number;
  max_mismatches?: number;
  max_3prime_mismatches?: number;
  na_conc_mM?: number;
  primer_conc_nM?: number;
  name?: string;
}

export interface DemoDataset {
  id: string;
  title: string;
  virus: string;
  target_gene: string;
  forward_primer: string;
  reverse_primer: string;
  probe: string;
  description: string;
  target_input: string;
}

export interface ProjectSummary {
  id: string;
  name: string;
  description?: string;
  created_at: string;
  analysis_count: number;
}

export interface AnalysisJobSummary {
  id: string;
  project_id?: string;
  name: string;
  forward_primer: string;
  reverse_primer: string;
  overall_classification?: string;
  total_sequences: number;
  candidates_count: number;
  algorithm_version: string;
  created_at: string;
}
