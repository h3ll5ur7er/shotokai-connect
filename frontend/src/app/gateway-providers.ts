import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { Provider, EnvironmentProviders } from '@angular/core';

import { IdentityGateway, TrainingGateway, WikiGateway } from './core/gateways';
import { HttpIdentityGateway, HttpTrainingGateway, HttpWikiGateway } from './core/http-gateways';
import { personaInterceptor } from './core/persona.interceptor';

/**
 * The application talks to the backend under /api.
 * The demo build replaces this file with demo/gateway-providers.ts (see angular.json).
 */
export const gatewayProviders: (Provider | EnvironmentProviders)[] = [
  provideHttpClient(withInterceptors([personaInterceptor])),
  { provide: IdentityGateway, useClass: HttpIdentityGateway },
  { provide: TrainingGateway, useClass: HttpTrainingGateway },
  { provide: WikiGateway, useClass: HttpWikiGateway },
];

/** Shown in the page footer, so that nobody mistakes a demo for the real thing. */
export const DATA_SOURCE_NOTE = '';
