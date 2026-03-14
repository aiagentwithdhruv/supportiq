import { PageHeader } from "@/components/layout/page-header";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export default function SettingsPage() {
  return (
    <div className="max-w-2xl">
      <PageHeader
        title="Settings"
        description="Configure AI behavior and system preferences"
      />

      <div className="mt-4 space-y-4">
        {/* AI Config */}
        <Card title="AI Configuration">
          <div className="space-y-4">
            <Input
              label="OpenAI Model"
              id="model"
              defaultValue="gpt-4o-mini"
              placeholder="e.g. gpt-4o, gpt-4o-mini"
            />
            <Input
              label="Max Tokens per Response"
              id="max-tokens"
              type="number"
              defaultValue="1024"
              placeholder="512 – 4096"
            />
            <div>
              <label className="block text-sm font-medium text-text-primary mb-1.5">
                System Prompt
              </label>
              <textarea
                rows={4}
                defaultValue="You are a helpful customer support assistant. Use the knowledge base to answer questions accurately and concisely."
                className="w-full rounded-md border border-input-border bg-surface px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20 resize-none"
              />
            </div>
            <div className="flex justify-end">
              <Button size="sm">Save AI Settings</Button>
            </div>
          </div>
        </Card>

        {/* Ticket settings */}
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
