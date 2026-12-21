import { ArticleStatus, Role, SessionStatus } from '../api/generated';

/** The German words for values the API sends as codes. */

export const ROLE_LABELS: Record<Role, string> = {
  member: 'Mitglied',
  'training-leader': 'Trainingsleitung',
  'assistant-leader': 'TL-Assistenz',
  committee: 'Gremium',
  'technical-commission': 'Technische Kommission',
  administration: 'Administration',
};

export const STATUS_LABELS: Record<SessionStatus, string> = {
  open: 'Offen',
  staffed: 'Besetzt',
  held: 'Durchgeführt',
  cancelled: 'Abgesagt',
};

/**
 * How members read the state of an article. The specification says "veröffentlicht"
 * for approved articles, but every article is visible; so the words say what the
 * Technical Commission has done. To be confirmed by the club (task SKS-5).
 */
export const ARTICLE_STATUS_LABELS: Record<ArticleStatus, string> = {
  new: 'Ungeprüft',
  'in-review': 'In Prüfung',
  published: 'Geprüft',
  'in-revision': 'In Änderung',
  deleted: 'Gelöscht',
};
