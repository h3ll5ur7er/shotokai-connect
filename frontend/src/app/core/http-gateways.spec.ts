import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { AttendanceGateway, IdentityGateway, TrainingGateway, WikiGateway } from './gateways';
import {
  HttpAttendanceGateway,
  HttpIdentityGateway,
  HttpTrainingGateway,
  HttpWikiGateway,
} from './http-gateways';
import { PersonaChoice } from './persona-choice';
import { PERSONA_HEADER, personaInterceptor } from './persona.interceptor';

describe('the gateways on the API', () => {
  let http: HttpTestingController;

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([personaInterceptor])),
        provideHttpClientTesting(),
        { provide: IdentityGateway, useClass: HttpIdentityGateway },
        { provide: TrainingGateway, useClass: HttpTrainingGateway },
        { provide: WikiGateway, useClass: HttpWikiGateway },
        { provide: AttendanceGateway, useClass: HttpAttendanceGateway },
      ],
    });
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('asks for the sessions of a period', async () => {
    const sessions = TestBed.inject(TrainingGateway).sessions('2027-01-01', '2027-01-31');

    const request = http.expectOne('/api/training/sessions?from=2027-01-01&to=2027-01-31');
    expect(request.request.method).toBe('GET');
    request.flush([]);
    expect(await sessions).toEqual([]);
  });

  it('takes over with PUT and withdraws with DELETE on the same address', () => {
    const training = TestBed.inject(TrainingGateway);

    void training.takeOver('abc');
    void training.withdraw('abc');

    const [put, del] = http.match('/api/training/sessions/abc/leaders/me');
    expect([put.request.method, del.request.method]).toEqual(['PUT', 'DELETE']);
  });

  it('tells the API which person is chosen, on every request', () => {
    TestBed.inject(PersonaChoice).choose('person-1');

    void TestBed.inject(IdentityGateway).me();
    void TestBed.inject(TrainingGateway).session('abc');

    expect(http.expectOne('/api/me').request.headers.get(PERSONA_HEADER)).toBe('person-1');
    expect(http.expectOne('/api/training/sessions/abc').request.headers.get(PERSONA_HEADER)).toBe(
      'person-1',
    );
  });

  it('sends no person while nobody is chosen', () => {
    void TestBed.inject(IdentityGateway).personas();

    expect(http.expectOne('/api/personas').request.headers.has(PERSONA_HEADER)).toBe(false);
  });

  it('searches the wiki with the text as q, and reads an article by its id', () => {
    const wiki = TestBed.inject(WikiGateway);

    void wiki.find('Mae Geri');
    void wiki.article('a1');

    expect(http.expectOne('/api/wiki/articles?q=Mae%20Geri').request.method).toBe('GET');
    expect(http.expectOne('/api/wiki/articles/a1').request.method).toBe('GET');
  });

  it('sends attendance as commands in one request', () => {
    const attendance = TestBed.inject(AttendanceGateway);

    void attendance.sheet('s1');
    void attendance.attendance('s1');
    void attendance.record('s1', [{ kind: 'add-member', personId: 'p1' }]);

    expect(http.expectOne('/api/training/sessions/s1/attendance/sheet').request.method).toBe('GET');
    expect(http.expectOne('/api/training/sessions/s1/attendance').request.method).toBe('GET');
    const recording = http.expectOne('/api/training/sessions/s1/attendance/commands').request;
    expect(recording.method).toBe('POST');
    expect(recording.body).toEqual({ commands: [{ kind: 'add-member', personId: 'p1' }] });
  });

  it('writes a note with PUT and searches notes with the text as q', () => {
    const training = TestBed.inject(TrainingGateway);

    void training.setNote('s1', 'Mae-Geri');
    void training.findNotes('heian shodan');

    const note = http.expectOne('/api/training/sessions/s1/note').request;
    expect([note.method, note.body]).toEqual(['PUT', { text: 'Mae-Geri' }]);
    expect(http.expectOne('/api/training/notes?q=heian%20shodan').request.method).toBe('GET');
  });

  it('reads and keeps the glossary on its own address', async () => {
    const wiki = TestBed.inject(WikiGateway);
    const entry = { term: 'Mae-Geri', otherWords: ['Fusstritt nach vorne'] };

    void wiki.glossary();
    void wiki.addTerm(entry);
    void wiki.changeTerm('t1', entry);
    const removed = wiki.removeTerm('t1');

    const [list, add] = http.match('/api/wiki/glossary');
    expect([list.request.method, add.request.method]).toEqual(['GET', 'POST']);
    expect(add.request.body).toEqual(entry);
    const [change, remove] = http.match('/api/wiki/glossary/t1');
    expect([change.request.method, change.request.body]).toEqual(['PUT', entry]);
    expect(remove.request.method).toBe('DELETE');
    remove.flush(null, { status: 204, statusText: 'No Content' });
    expect(await removed).toBeUndefined();
  });

  it('hands failures on with their code', async () => {
    const session = TestBed.inject(TrainingGateway).session('missing');

    http
      .expectOne('/api/training/sessions/missing')
      .flush({ code: 'not-found' }, { status: 404, statusText: 'Not Found' });

    await expect(session).rejects.toMatchObject({ status: 404, error: { code: 'not-found' } });
  });
});
