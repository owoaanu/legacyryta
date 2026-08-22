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
}

export interface TOCItem {
  chapter_index: number;
  title: string;
  visible: boolean;
  level: number;
}

export interface BookAST {
  metadata: Metadata;
  styling: StyleConfig;
  chapters: Chapter[];
  toc: TOCItem[];
}
