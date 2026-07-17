"use client";

import Link from "next/link";
import WorkspaceFrame from "@/components/workspace-frame";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { Table } from "@/components/ui/table";
import { customers } from "@/lib/mock-data";

export default function CustomersPage() {
  return (
    <WorkspaceFrame title="Customers" subtitle="Customer directory with ticket and activity context.">
      <section className="span-12">
        <Card title="Customer Database">
          <Table>
            <thead>
              <tr>
                <th>Customer name</th>
                <th>Email</th>
                <th>Organization</th>
                <th>Total tickets</th>
                <th>Last activity</th>
              </tr>
            </thead>
            <tbody>
              {customers.map((customer) => (
                <tr key={customer.id}>
                  <td>
                    <Link href={`/customers/${customer.id}`}>{customer.name}</Link>
                  </td>
                  <td>{customer.email}</td>
                  <td>{customer.organization}</td>
                  <td>{customer.totalTickets}</td>
                  <td>
                    <Badge tone="info">{customer.lastActivity}</Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Card>
      </section>
    </WorkspaceFrame>
  );
}
