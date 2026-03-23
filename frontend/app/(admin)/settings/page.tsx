'use client';

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { PageHeader } from '@/components/layout/page-header';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Loader2 } from 'lucide-react';

interface AIConfig {
  model: string;
  temperature: number;
  max_tokens: number;
  system_prompt: string;
  auto_suggest_replies: boolean;
  confidence_threshold: number;
  max_context_chunks: number;
  embedding_model: string;
}

interface AIConfigResponse {
  data: AIConfig;
}

export default function SettingsPage() {
  const [config, setConfig] = useState<AIConfig | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    async function loadConfig() {
      try {
        const res = await api.get<AIConfigResponse>('/admin/config/ai');
        setConfig(res.data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load AI config');
      } finally {
        setLoading(false);
      }
    }
    loadConfig();
  }, []);

  async function handleSave() {
    if (!config) return;
    setSaving(true);
    setError(null);
    setSuccess(false);
    try {
      await api.patch('/admin/config/ai', {
        model: config.model,
        temperature: config.temperature,
        max_tokens: config.max_tokens,
        system_prompt: config.system_prompt,
        max_context_chunks: config.max_context_chunks,
      });
      setSuccess(true);
      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save AI config');
    } finally {
      setSaving(false);
    }
  }

  function updateField<K extends keyof AIConfig>(key: K, value: AIConfig[K]) {
    setConfig((prev) => (prev ? { ...prev, [key]: value } : prev));
  }

  return (
    <div className="max-w-2xl">
      <PageHeader
        title="Settings"
        description="Configure AI behavior and system preferences"
      />

      <div className="mt-4 space-y-4">
        {/* AI Config */}
        <Card title="AI Configuration">
          {loading ? (
            <div className="flex items-center justify-center py-12">
              <Loader2 size={24} className="animate-spin text-text-muted" />
            </div>
          ) : error && !config ? (
            <div className="py-8 text-center text-sm text-error">{error}</div>
          ) : config ? (
            <div className="space-y-4">
              <Input
                label="OpenAI Model"
                id="model"
                value={config.model}
                onChange={(e) => updateField('model', e.target.value)}
                placeholder="e.g. gpt-4o, gpt-4o-mini"
              />

              <div>
                <label
                  htmlFor="temperature"
                  className="block text-sm font-medium text-text-primary mb-1.5"
                >
                  Temperature ({config.temperature})
                </label>
                <input
                  id="temperature"
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={config.temperature}
                  onChange={(e) =>
                    updateField('temperature', parseFloat(e.target.value))
                  }
                  className="w-full accent-brand"
                />
                <div className="flex justify-between text-xs text-text-muted mt-1">
                  <span>0 (Precise)</span>
                  <span>1 (Creative)</span>
                </div>
              </div>

              <Input
                label="Max Tokens per Response"
                id="max-tokens"
                type="number"
                value={String(config.max_tokens)}
                onChange={(e) =>
                  updateField('max_tokens', parseInt(e.target.value, 10) || 0)
                }
                placeholder="512 – 4096"
              />

              <div>
                <label
                  htmlFor="system-prompt"
                  className="block text-sm font-medium text-text-primary mb-1.5"
                >
                  System Prompt
                </label>
                <textarea
                  id="system-prompt"
                  rows={4}
                  value={config.system_prompt}
                  onChange={(e) => updateField('system_prompt', e.target.value)}
                  className="w-full rounded-md border border-input-border bg-surface px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20 resize-none"
                />
              </div>

              <Input
                label="Max Context Chunks"
                id="max-context-chunks"
                type="number"
                value={String(config.max_context_chunks)}
                onChange={(e) =>
                  updateField(
                    'max_context_chunks',
                    parseInt(e.target.value, 10) || 0
                  )
                }
                placeholder="1 – 20"
              />

              {error && (
                <p className="text-sm text-error">{error}</p>
              )}
              {success && (
                <p className="text-sm text-success">AI settings saved successfully.</p>
              )}

              <div className="flex justify-end">
                <Button size="sm" onClick={handleSave} disabled={saving}>
                  {saving ? (
                    <>
                      <Loader2 size={14} className="mr-1.5 animate-spin" />
                      Saving…
                    </>
                  ) : (
                    'Save AI Settings'
                  )}
                </Button>
              </div>
            </div>
          ) : null}
        </Card>

        {/* Ticket settings — static placeholder */}
        <Card title="Ticket Settings">
          <div className="space-y-4">
            <Input
              label="Auto-close after (days)"
              id="auto-close"
              type="number"
              defaultValue="7"
            />
            <Input
              label="SLA response target (hours)"
              id="sla"
              type="number"
              defaultValue="4"
            />
            <div className="flex justify-end">
              <Button size="sm">Save Ticket Settings</Button>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}
