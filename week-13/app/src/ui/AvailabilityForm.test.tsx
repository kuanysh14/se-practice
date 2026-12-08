// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { AvailabilityForm } from './AvailabilityForm';

afterEach(cleanup);

const submit = () => fireEvent.click(screen.getByRole('button', { name: 'Check availability' }));
const status = () => screen.getByRole('status').textContent;

describe('AvailabilityForm', () => {
  it('shows the result for the default request', () => {
    render(<AvailabilityForm />);
    submit();
    expect(status()).toContain('available:');
  });

  it('clears a stale result after an edit, then shows the new one', () => {
    render(<AvailabilityForm />);
    submit();
    fireEvent.change(screen.getByLabelText('Start (HH:MM)'), { target: { value: '10:30' } });
    expect(status()).toBe('');
    submit();
    expect(status()).toContain('overlap:');
  });

  it('treats an empty duration as invalid', () => {
    render(<AvailabilityForm />);
    fireEvent.change(screen.getByLabelText('Duration (minutes)'), { target: { value: '' } });
    submit();
    expect(status()).toContain('invalid_time:');
  });
});
