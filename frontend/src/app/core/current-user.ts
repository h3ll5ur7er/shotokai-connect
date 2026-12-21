import { Injectable, computed, effect, inject, resource } from '@angular/core';

import { Me, Permission } from '../api/generated';
import { IdentityGateway } from './gateways';
import { PersonaChoice } from './persona-choice';

/** The signed-in person and what they may do. Follows the persona choice. */
@Injectable({ providedIn: 'root' })
export class CurrentUser {
  private readonly identity = inject(IdentityGateway);
  private readonly choice = inject(PersonaChoice);

  private readonly loaded = resource({
    params: () => this.choice.id() ?? undefined,
    loader: () => this.identity.me(),
  });

  readonly me = computed<Me | undefined>(() =>
    this.choice.id() && !this.loaded.error() ? this.loaded.value() : undefined,
  );

  constructor() {
    // A chosen person the backend no longer knows: back to the sign-in.
    effect(() => {
      if (this.loaded.error()) {
        this.choice.clear();
      }
    });
  }

  may(permission: Permission): boolean {
    return this.me()?.permissions.includes(permission) ?? false;
  }
}
