import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

import { CurrentUser } from './core/current-user';
import { PersonaChoice } from './core/persona-choice';
import { DATA_SOURCE_NOTE } from './gateway-providers';

/** The frame around every screen: club header, navigation, and who is signed in. */
@Component({
  selector: 'app-root',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  host: { '[class.signed-in]': '!!user.me()' },
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App {
  private readonly choice = inject(PersonaChoice);
  private readonly router = inject(Router);
  protected readonly user = inject(CurrentUser);
  protected readonly note = DATA_SOURCE_NOTE;
  protected readonly navigation = [
    { path: '/start', label: 'Start' },
    { path: '/kalender', label: 'Kalender' },
    { path: '/notizen', label: 'Notizen' },
    { path: '/wiki', label: 'Wiki' },
  ];

  protected signOut(): Promise<boolean> {
    this.choice.clear();
    return this.router.navigateByUrl('/anmelden');
  }
}
