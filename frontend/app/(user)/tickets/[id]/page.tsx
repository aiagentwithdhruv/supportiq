import { PageHeader } from "@/components/layout/page-header";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ArrowLeft } from "lucide-react";
import Link from "next/link";

interface TicketDetailPageProps {
  params: Promise<{ id: string }>;
}

export default async function TicketDetailPage({ params }: TicketDetailPageProps) {
  const { id } = await params;

  return (
    <div className="max-w-3xl mx-auto">
      <div className="mb-4">
        <Link
          href="/tickets"
          className="inline-flex items-center gap-1.5 text-sm text-text-muted hover:text-text-primary transition-colors"
        >
          <ArrowLeft size={14} />
          Back to tickets
        </Link>
      </div>

      <PageHeader title={`Ticket #${id}`} />

      <div className="mt-4 space-y-4">
        {/* Ticket meta */}
        <Card title="Details">
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <p className="text-text-muted">Status</p>
              <Badge status="open" className="mt-1" />
            </div>
            <div>
              <p className="text-text-muted">Priority</p>
              <Badge priority="medium" className="mt-1" />
            </div>
            <div>
              <p className="text-text-muted">Created</p>
              <p className="text-text-primary font-medium mt-1">—</p>
            </div>
            <div>
              <p className="text-text-muted">Assigned to</p>
              <p className="text-text-primary font-medium mt-1">Unassigned</p>
            </div>
          </div>
        </Card>

        {/* Conversation thread */}
        <Card title="Conversation">
          <div className="py-8 text-center text-text-muted text-sm">
            No messages in this ticket yet.
          </div>
        </Card>

        {/* Reply input */}
        <Card>
          <div className="space-y-3">
            <label className="block text-sm font-medium text-text-primary">
              Add a reply
            </label>
            <textarea
              rows={4}
              placeholder="Describe your issue or provide an update..."
              className="w-full rounded-md border border-input-border bg-surface px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20 resize-none"
            />
            <div className="flex justify-end">
              <Button size="sm">Send reply</Button>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}
