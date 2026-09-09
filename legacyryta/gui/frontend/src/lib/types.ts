export interface TextRun {
  text: string;
  bold?: boolean;
  italic?: boolean;
  code?: boolean;
  underline?: boolean;
  strikethrough?: boolean;
  superscript?: boolean;
  subscript?: boolean;
  small_caps?: boolean;
  link_url?: string | null;
  footnote_id?: string | null;
}

export interface BaseBlock {
  type: string;
  [key: string]: any;
}

export interface ParagraphBlock extends BaseBlock {
  type: 'paragraph';
  text: string;
  runs?: TextRun[];
  align?: 'left' | 'center' | 'right' | 'justify' | null;
  line_height?: number | null;
  use_dropcap?: boolean;
  dropcap_chars?: number;
  small_caps_first_line?: boolean;
  no_indent?: boolean;
}

export interface HeadingBlock extends BaseBlock {
  type: 'heading';
  level: number;
  text: string;
  runs?: TextRun[];
  align?: 'left' | 'center' | 'right' | 'justify' | null;
  line_height?: number | null;
  include_in_toc?: boolean;
  page_break_before?: boolean;
}

export interface QuoteBlock extends BaseBlock {
  type: 'quote';
  text: string;
  runs?: TextRun[];
  author?: string | null;
  source_work?: string | null;
  quote_style?: 'classic' | 'epigraph' | 'pull_quote' | 'poetry';
  children?: BlockNode[];
}

export interface CalloutBlock extends BaseBlock {
  type: 'callout';
  callout_type: string;
  title?: string | null;
  body: string;
  accent_color?: string | null;
  icon?: string | null;
  children?: BlockNode[];
}

export interface ListBlock extends BaseBlock {
  type: 'list';
  ordered?: boolean;
  bullet_style?: string;
  tight?: boolean;
  items: string[];
}

export interface ImageBlock extends BaseBlock {
  type: 'image';
  src: string;
  caption?: string | null;
  alt?: string | null;
  width_mode?: 'inline' | 'full_width' | 'full_bleed' | 'spread';
}

export interface CommentBlock extends BaseBlock {
  type: 'comment';
  text: string;
  author?: string | null;
  resolved?: boolean;
  timestamp?: string | null;
}

export interface SceneBreakBlock extends BaseBlock {
  type: 'scene_break';
  ornament?: string | null;
  spacing_top?: number;
  spacing_bottom?: number;
}

export interface TableBlock extends BaseBlock {
  type: 'table';
  headers: string[];
  rows: string[][];
  caption?: string | null;
  stripe_rows?: boolean;
  bordered?: boolean;
}

export interface FootnoteBlock extends BaseBlock {
  type: 'footnote';
  marker: string;
  content: string;
  runs?: TextRun[];
}

export interface CodeBlockNode extends BaseBlock {
  type: 'code_block';
  language?: string | null;
  code: string;
  caption?: string | null;
  show_line_numbers?: boolean;
}

export interface PageBreakBlock extends BaseBlock {
  type: 'page_break';
  break_type?: 'standard' | 'even_page' | 'odd_page' | 'column';
}

export interface ContainerBlock extends BaseBlock {
  type: 'container';
  children: BlockNode[];
}

export type BlockNode =
  | ParagraphBlock
  | HeadingBlock
  | QuoteBlock
  | CalloutBlock
  | ListBlock
  | ImageBlock
  | CommentBlock
  | SceneBreakBlock
  | TableBlock
  | FootnoteBlock
  | CodeBlockNode
  | PageBreakBlock
  | ContainerBlock;

export type SectionType =
  | 'half_title'
  | 'title_page'
  | 'copyright'
  | 'dedication'
  | 'epigraph'
  | 'foreword'
  | 'preface'
  | 'acknowledgements'
  | 'toc'
  | 'introduction'
  | 'part'
  | 'chapter'
  | 'appendix'
  | 'bibliography'
  | 'references'
  | 'glossary'
  | 'index'
  | 'about_author'
  | 'other_books'
  | 'colophon';

export interface Chapter {
  title: string;
  subtitle?: string | null;
  section_type: SectionType;
  author?: string | null;
  heading_image?: string | null;
  use_dropcap?: boolean;
  small_caps_first_line?: boolean;
  no_indent_first_paragraph?: boolean;
  template_id?: string;
  blocks: BlockNode[];
  align?: 'left' | 'center' | 'right' | 'justify' | null;
  line_height?: number | null;
  synopsis?: string | null;
  pov_character?: string | null;
  color_label?: string | null;
  status?: string | null;
}

export interface Metadata {
  title: string;
  subtitle?: string | null;
  author: string;
  publisher?: string | null;
  language: string;
  keywords?: string[];
  isbn_print?: string | null;
  isbn_ecopy?: string | null;
  edition?: string | null;
  copyright_year?: string | null;
  copyright_holder?: string | null;
  publisher_logo?: string | null;
  series_name?: string | null;
  series_number?: string | null;
  series_total?: string | null;
  cover_image?: string | null;
  back_cover_image?: string | null;
  description?: string | null;
  rights?: string | null;
}

export interface StyleConfig {
  preset: string;
  paper_size: string;
  margin_top: number;
  margin_bottom: number;
  margin_left: number;
  margin_right: number;
  gutter: number;
  font_body: string;
  font_headings: string;
  font_dropcap?: string;
  font_size_body: number;
  font_size_headings: number;
  font_size_header?: number;
  font_size_footer?: number;
  font_size_title?: number;
  font_size_subtitle?: number;
  font_size_author?: number;
  font_size_publisher?: number;
  font_size_chapter_title?: number;
  font_size_chapter_number?: number;
  font_size_chapter_subtitle?: number;
  primary_color: string;
  secondary_color: string;
  page_numbering_style?: string;
  page_numbering_front_matter?: string;
  page_numbering_body?: string;
  page_numbering_start?: number;
  page_number_position?: string;
  heading_numbering_top?: string;
  heading_numbering_sub?: string;
  use_dropcap_globally?: boolean;
  line_height?: number;
  paragraph_indent?: number;
  paragraph_spacing?: number;
  text_alignment?: string;
  scene_break_style?: string;
  scene_break_ornament?: string;
  chapter_opening_style?: string;
  first_paragraph_style?: string;
  header_content_verso?: string;
  header_content_recto?: string;
  // Typography controls (FEAT-004, FEAT-016)
  widow_prevention?: boolean;
  orphan_prevention?: boolean;
  widows_cost?: number;
  orphans_cost?: number;
  hyphenate?: boolean;
  hyphenate_lang?: string;
  direction?: 'ltr' | 'rtl';
}

export interface ChapterReadingStat {
  chapter_index: number;
  title: string;
  word_count: number;
  reading_time_minutes: number;
  flesch_reading_ease: number;
  grade_level: number;
  dialogue_percent: number;
  narrative_percent: number;
}

export interface ReadingAnalytics {
  status: string;
  total_words: number;
  total_characters: number;
  total_sentences: number;
  total_paragraphs: number;
  reading_time: {
    average_wpm: number;
    minutes: number;
    formatted: string;
    slow_audiobook_minutes: number;
    fast_skim_minutes: number;
  };
  readability: {
    flesch_reading_ease: number;
    flesch_kincaid_grade: number;
    reading_level_label: string;
    target_audience: string;
  };
  dialogue_narrative: {
    dialogue_words: number;
    narrative_words: number;
    dialogue_percent: number;
    narrative_percent: number;
  };
  vocabulary: {
    unique_words: number;
    type_token_ratio: number;
    lexical_diversity_percent: number;
  };
  chapters: ChapterReadingStat[];
}

export interface TOCItem {
  chapter_index: number;
  title: string;
  visible: boolean;
  level: number;
}

export interface CharacterEntry {
  id: string;
  name: string;
  role?: string;
  notes?: string;
  tags?: string[];
  traits?: string[];
  image?: string | null;
}

export interface LocationEntry {
  id: string;
  name: string;
  desc?: string;
  tags?: string[];
}

export interface PlotThreadEntry {
  id: string;
  title: string;
  notes?: string;
  status: 'active' | 'resolved' | 'abandoned' | string;
}

export interface StoryBible {
  characters: CharacterEntry[];
  locations: LocationEntry[];
  plot_threads: PlotThreadEntry[];
  scratchpad: string;
}

export interface BookAST {
  metadata: Metadata;
  styling: StyleConfig;
  chapters: Chapter[];
  toc: TOCItem[];
  story_bible?: StoryBible;
}

// Phase 5 Types: Wrap Cover Studio, POD Packager, Real-Time Collaboration
export interface CoverDimensions {
  trim_size: string;
  trim_width: number;
  trim_height: number;
  spine_width: number;
  spine_width_mm: number;
  total_width: number;
  total_height: number;
  bleed: number;
  hinge_margin: number;
  wrap_margin: number;
  back_cover_x: number;
  spine_x: number;
  front_cover_x: number;
  spine_right_x: number;
  barcode_box: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
  text_safety_margin: number;
  can_have_spine_text: boolean;
}

export interface CoverConfig {
  title: string;
  subtitle?: string;
  author: string;
  blurb?: string;
  author_bio?: string;
  publisher?: string;
  isbn?: string;
  trim_size: string;
  page_count: number;
  paper_type: string;
  binding: string;
  background_color: string;
  spine_color?: string;
  show_guides?: boolean;
}

export interface PreflightCheckItem {
  check: string;
  title: string;
  message: string;
  details?: string;
}

export interface DistributionAuditReport {
  status: 'passed' | 'warning' | 'failed';
  compliance_score: number;
  estimated_pages: number;
  errors: PreflightCheckItem[];
  warnings: PreflightCheckItem[];
  passed: PreflightCheckItem[];
  metadata_summary: {
    title: string;
    author: string;
    isbn_print?: string;
    trim_size: string;
  };
  cover_dimensions: CoverDimensions;
}

export interface CollaborationPeer {
  peer_id: string;
  name: string;
  role: string;
  color: string;
  active_chapter_id?: string | null;
  joined_at: number;
}

export interface ChapterLockInfo {
  peer_id: string;
  name: string;
  color: string;
  acquired_at: number;
}

export interface CollaborationActivityEvent {
  id: string;
  actor_name: string;
  actor_color: string;
  action: string;
  timestamp: number;
}

export interface CollaborationChatMessage {
  id: string;
  peer_id: string;
  name: string;
  role: string;
  color: string;
  text: string;
  timestamp: number;
}

export interface CompileSaveResponse {
  status: string;
  filename: string;
  filepath: string;
  size_bytes: number;
  target: string;
  dest_dir: string;
}


