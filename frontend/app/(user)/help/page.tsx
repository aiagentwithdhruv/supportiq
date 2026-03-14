import { PageHeader } from "@/components/layout/page-header";
import { Card } from "@/components/ui/card";
import { BookOpen, Search } from "lucide-react";

const PLACEHOLDER_CATEGORIES = [
  { title: "Getting Started", articles: 5 },
  { title: "Account & Billing", articles: 8 },
  { title: "Troubleshooting", articles: 12 },
  { title: "Integrations", articles: 6 },
];

export default function HelpPage() {
  return (
    <div className="max-w-4xl mx-auto">
      <PageHeader
        title="Help Center"
        description="Find answers to your questions"
      />

      {/* Search */}
      <div className="mt-4 relative">
        <Search
          className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted"
          size={16}
        />
        <input
          type="text"
          placeholder="Search help articles..."
          className="w-full h-11 rounded-md border border-input-border bg-surface pl-9 pr-4 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20"
        />
      </div>

      {/* Categories */}
      <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 gap-4">
        {PLACEHOLDER_CATEGORIES.map((cat) => (
          <Card key={cat.title} className="hover:border-brand/40 cursor-pointer transition-colors">
            <div className="flex items-start gap-3">
              <div className="flex-shrink-0 w-9 h-9 rounded-lg bg-brand/10 flex items-center justify-center">
                <BookOpen size={18} className="text-brand" />
              </div>
              <div>
                <p className="text-sm font-semibold text-text-primary">{cat.title}</p>
                <p className="text-xs text-text-muted mt-0.5">{cat.articles} articles</p>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
