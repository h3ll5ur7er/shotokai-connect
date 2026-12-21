import { Role, SessionStatus } from '../api/generated';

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
