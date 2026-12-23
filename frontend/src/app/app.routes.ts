import { Routes } from '@angular/router';

import { signedIn } from './core/signed-in.guard';

export const routes: Routes = [
  {
    path: 'anmelden',
    title: 'Anmelden · Shotokai Connect',
    loadComponent: () => import('./sign-in/sign-in-page').then((m) => m.SignInPage),
  },
  {
    path: '',
    canActivate: [signedIn],
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'start' },
      {
        path: 'start',
        title: 'Start · Shotokai Connect',
        loadComponent: () => import('./start/start-page').then((m) => m.StartPage),
      },
      {
        path: 'kalender',
        title: 'Kalender · Shotokai Connect',
        loadComponent: () => import('./training/calendar-page').then((m) => m.CalendarPage),
      },
      {
        path: 'kalender/:id',
        title: 'Training · Shotokai Connect',
        loadComponent: () => import('./training/session-page').then((m) => m.SessionPage),
      },
      {
        path: 'kalender/:id/anwesenheit',
        title: 'Anwesenheit · Shotokai Connect',
        loadComponent: () => import('./attendance/attendance-page').then((m) => m.AttendancePage),
      },
      {
        path: 'notizen',
        title: 'Trainingsnotizen · Shotokai Connect',
        loadComponent: () => import('./notes/notes-page').then((m) => m.NotesPage),
      },
      {
        path: 'wiki',
        title: 'Wiki · Shotokai Connect',
        loadComponent: () => import('./wiki/wiki-page').then((m) => m.WikiPage),
      },
      {
        path: 'wiki/glossar',
        title: 'Glossar · Shotokai Connect',
        loadComponent: () => import('./glossary/glossary-page').then((m) => m.GlossaryPage),
      },
      {
        path: 'wiki/:id',
        title: 'Artikel · Shotokai Connect',
        loadComponent: () => import('./wiki/article-page').then((m) => m.ArticlePage),
      },
    ],
  },
  { path: '**', redirectTo: '' },
];
