import { describe, expect, it } from 'vitest';
import { greeting } from './greeting';

describe('greeting', () => {
  it('includes the project name', () => {
    expect(greeting('Example')).toBe('Hello from Example');
  });
});
