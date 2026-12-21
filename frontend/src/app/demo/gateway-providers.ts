import { Provider, inject } from '@angular/core';

import demoData from '../../../../demo/demo-data.json';
import { TODAY } from '../core/clock';
import { AttendanceGateway, IdentityGateway, TrainingGateway, WikiGateway } from '../core/gateways';
import {
  DemoAttendanceGateway,
  DemoIdentityGateway,
  DemoTrainingGateway,
  DemoWikiGateway,
} from './demo-gateways';
import { DemoData, DemoWorld } from './demo-world';

/**
 * The demo build: no backend, everything answered from memory with fictitious data.
 * Takes the place of ../gateway-providers.ts (see the "demo" configuration in angular.json).
 */
export const gatewayProviders: Provider[] = [
  { provide: DemoWorld, useFactory: () => new DemoWorld(demoData as DemoData, inject(TODAY)()) },
  { provide: IdentityGateway, useClass: DemoIdentityGateway },
  { provide: TrainingGateway, useClass: DemoTrainingGateway },
  { provide: AttendanceGateway, useClass: DemoAttendanceGateway },
  { provide: WikiGateway, useClass: DemoWikiGateway },
];

export const DATA_SOURCE_NOTE =
  'Demo mit erfundenen Daten. Änderungen gehen beim Neuladen der Seite verloren.';
