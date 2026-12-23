import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  computed,
  inject,
  resource,
  signal,
  viewChild,
} from '@angular/core';
import { RouterLink } from '@angular/router';

import { GlossaryEntry } from '../api/generated';
import { attempt } from '../core/attempt';
import { CurrentUser } from '../core/current-user';
import { WikiGateway } from '../core/gateways';
import { messageFor } from '../core/problem';

const INCOMPLETE = 'Ein Eintrag braucht einen Begriff und mindestens ein anderes Wort dafür.';

/**
 * The glossary: karate terms with other words for them. Everyone reads it; those
 * who keep it add, change and remove entries in the same place.
 */
@Component({
  selector: 'app-glossary-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [RouterLink],
  templateUrl: './glossary-page.html',
  styleUrl: './glossary-page.css',
})
export class GlossaryPage {
  private readonly wiki = inject(WikiGateway);
  private readonly user = inject(CurrentUser);

  private readonly loaded = resource({ loader: () => this.wiki.glossary() });

  protected readonly entries = computed(() => (this.loaded.hasValue() ? this.loaded.value() : []));
  protected readonly loading = this.loaded.isLoading;
  protected readonly loadFailure = computed(() =>
    this.loaded.error() ? messageFor(this.loaded.error()) : '',
  );
  protected readonly canChange = computed(() => this.user.may('glossary.write'));

  /** The entry in the form. None while a new one is written. */
  protected readonly editing = signal<GlossaryEntry | undefined>(undefined);
  /** The entry whose removal waits for a yes. */
  protected readonly removing = signal<string | undefined>(undefined);
  protected readonly failure = signal('');
  protected readonly busy = signal(false);
  private readonly termField = viewChild<ElementRef<HTMLInputElement>>('term');

  /** Puts the entry into the form, or empties the form for a new one, and goes there. */
  protected edit(entry?: GlossaryEntry): void {
    this.failure.set('');
    this.removing.set(undefined);
    this.editing.set(entry);
    // On a phone the form is below the list; focusing the field brings it into view.
    this.termField()?.nativeElement.focus();
  }

  protected cancel(form: HTMLFormElement): void {
    this.failure.set('');
    this.editing.set(undefined);
    form.reset();
  }

  protected async save(event: Event, term: string, otherWords: string): Promise<void> {
    event.preventDefault();
    const entry = {
      term: term.trim(),
      otherWords: otherWords
        .split(',')
        .map((word) => word.trim())
        .filter(Boolean),
    };
    if (!entry.term || entry.otherWords.length === 0) {
      this.failure.set(INCOMPLETE);
      return;
    }
    const editing = this.editing();
    const saved = await this.change(() =>
      editing ? this.wiki.changeTerm(editing.id, entry) : this.wiki.addTerm(entry),
    );
    if (saved) {
      this.editing.set(undefined);
      (event.target as HTMLFormElement).reset();
    }
  }

  protected async remove(entry: GlossaryEntry): Promise<void> {
    await this.change(() => this.wiki.removeTerm(entry.id));
    this.removing.set(undefined);
    if (this.editing()?.id === entry.id) {
      this.editing.set(undefined);
    }
  }

  private async change(action: () => Promise<unknown>): Promise<boolean> {
    this.busy.set(true);
    const done = await attempt(this.failure, action);
    if (done) {
      this.loaded.reload();
    }
    this.busy.set(false);
    return done;
  }
}
