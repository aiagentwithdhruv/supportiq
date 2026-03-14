import { PageHeader } from "@/components/layout/page-header";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Ticket, Plus } from "lucide-react";

export default function TicketsPage() {
  return (
    <div className="max-w-4xl mx-auto">
      <PageHeader
        title="My Tickets"
        description="Track the status of your support requests"
        action={
          <Button size="sm">
            <Plus size={16} className="mr-1.5" />
            New Ticket
          </Button>
        }
      />

      {/* Empty state */}
      <Card className="mt-4">
        <div className="py-16 flex flex-col items-center justify-center text-center">
          <Ticket className="text-text-muted mb-3" size={40} strokeWidth={1.5} />
          <p className="text-sm font-medium text-text-primary">No tickets yet</p>
          <p className="text-sm text-text-muted mt-1">
            Your support tickets will appear here
          </p>
          <Button variant="secondary" size="sm" className="mt-4">
            Create your first ticket
          </Button>
        </div>
      </Card>
    </div>
  );
}
