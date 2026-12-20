import { resolveDevBypass } from '../src/config/devBypass';

describe('resolveDevBypass', () => {
  it('is enabled only for a dev build with the flag set to "true"', () => {
    expect(resolveDevBypass(true, 'true')).toBe(true);
  });

  it('is never enabled in a release build, even with the flag set', () => {
    expect(resolveDevBypass(false, 'true')).toBe(false);
  });

  it.each([undefined, '', 'false', 'TRUE', '1', 'yes'])(
    'is disabled in a dev build when the flag is %p',
    (flag) => {
      expect(resolveDevBypass(true, flag)).toBe(false);
    }
  );
});
