import { PageHeader } from "@/components/layout/page-header";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Avatar } from "@/components/ui/avatar";
import { UserPlus } from "lucide-react";

const PLACEHOLDER_AGENTS = [
  { name: "Alice Johnson", email: "alice@company.com", status: "online" as const, tickets: 12 },
  { name: "Bob Martinez", email: "bob@company.com", status: "busy" as const, tickets: 8 },
  { name: "Carol White", email: "carol@company.com", status: "offline" as const, tickets: 0 },
];

export default function AgentsPage() {
  return (
    <div>
      <PageHeader
        title="Agents"
        description="Manage support agents and their assignments"
        action={
          <Button size="sm">
            <UserPlus size={16} className="mr-1.5" />
            Invite Agent
          </Button>
        }
      />

      <Card className="mt-4">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border">
              <th className="text-left py-3 px-4 text-xs font-semibold text-text-muted uppercase tracking-wide">
                Agent
              </th>
              <th className="text-left py-3 px-4 text-xs font-semibold text-text-muted uppercase tracking-wide">
                Status
              </th>
              <th className="text-left py-3 px-4 text-xs font-semibold text-text-muted uppercase tracking-wide">
                Open Tickets
              </th>
              <th className="py-3 px-4" />
            </tr>
          </thead>
          <tbody>
            {PLACEHOLDER_AGENTS.map((agent) => (
              <tr key={agent.email} className="border-b border-border last:border-0 hover:bg-bg transition-colors">
                <td className="py-3 px-4">
                  <div className="flex items-center gap-3">
                    <Avatar name={agent.name} size="sm" />
                    <div>
                      <p className="font-medium text-text-primary">{agent.name}</p>
                      <p className="text-xs text-text-muted">{agent.email}</p>
                    </div>
                  </div>
                </td>
                <td className="py-3 px-4">
                  <Badge status={agent.status} />
                </td>
                <td className="py-3 px-4 text-text-primary">{agent.tickets}</td>
                <td className="py-3 px-4 text-right">
                  <Button variant="tertiary" size="sm">Edit</Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
}
