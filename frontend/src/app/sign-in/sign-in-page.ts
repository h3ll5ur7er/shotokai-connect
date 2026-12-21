import { ChangeDetectionStrategy, Component, computed, inject, resource } from '@angular/core';
import { Router } from '@angular/router';

import { Persona, Role } from '../api/generated';
import { IdentityGateway } from '../core/gateways';
import { ROLE_LABELS } from '../core/labels';
import { PersonaChoice } from '../core/persona-choice';
import { messageFor } from '../core/problem';

/**
 * Demo sign-in: pick the person to try the application as.
 * A stand-in until personal sign-in exists (task SKS-16).
 */
@Component({
  selector: 'app-sign-in-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './sign-in-page.html',
  styleUrl: './sign-in-page.css',
})
export class SignInPage {
  private readonly identity = inject(IdentityGateway);
  private readonly choice = inject(PersonaChoice);
  private readonly router = inject(Router);

  private readonly loaded = resource({ loader: () => this.identity.personas() });

  protected readonly personas = computed(() => (this.loaded.hasValue() ? this.loaded.value() : []));
  protected readonly loadFailure = computed(() =>
    this.loaded.error() ? messageFor(this.loaded.error()) : '',
  );

  protected rolesOf(persona: Persona): string {
    return persona.roles.map((role: Role) => ROLE_LABELS[role]).join(' · ');
  }

  protected signInAs(persona: Persona): Promise<boolean> {
    this.choice.choose(persona.id);
    return this.router.navigateByUrl('/start');
  }
}
