'use client';

import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { executeAITaskAction } from './actions';
import { toast } from 'sonner';

type Prospect = {
  id: number;
  [key: string]: any;
};

type Column = {
  name: string;
  type: 'data' | 'ai-task';
};

export default function PersonalizedOutreachPage() {
  const [prospects, setProspects] = useState<Prospect[]>([
    {
      id: 1,
      'Prospect Name': 'Acme Corp',
      'Website Content': 'SaaS for e-commerce logistics.',
      'LinkedIn Profile': 'linkedin.com/company/acme-corp',
    },
  ]);
  const [columns, setColumns] = useState<Column[]>([
    { name: 'Prospect Name', type: 'data' },
    { name: 'Website Content', type: 'data' },
    { name: 'LinkedIn Profile', type: 'data' },
  ]);
  const [newColumnName, setNewColumnName] = useState('');
  const [generating, setGenerating] = useState<Record<string, boolean>>({});

  const handleAddProspect = () => {
    setProspects([
      ...prospects,
      { id: Date.now(), 'Prospect Name': `Prospect ${prospects.length + 1}` },
    ]);
  };

  const handleAddColumn = () => {
    if (newColumnName && !columns.some((c) => c.name === newColumnName)) {
      setColumns([...columns, { name: newColumnName, type: 'ai-task' }]);
      setNewColumnName('');
    }
  };

  const handleInputChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>,
    prospectId: number,
    columnName: string
  ) => {
    setProspects((prevProspects) =>
      prevProspects.map((p) => {
        if (p.id === prospectId) {
          return { ...p, [columnName]: e.target.value };
        }
        return p;
      })
    );
  };

  const generateSingleTask = async (prospect: Prospect, task: string) => {
    const generationKey = `${prospect.id}-${task}`;
    setGenerating((prev) => ({ ...prev, [generationKey]: true }));
    try {
      const context = { ...prospect };
      delete context.id;
      const result = await executeAITaskAction(context, task);
      return { prospectId: prospect.id, task, result };
    } catch (error) {
      console.error(
        `Error generating outreach for prospect ${prospect.id}, task ${task}:`,
        error
      );
      toast.error(`Failed to generate for ${prospect['Prospect Name']} - ${task}.`);
      return null;
    } finally {
      setGenerating((prev) => ({ ...prev, [generationKey]: false }));
    }
  };

  const handleGenerate = async (prospectId: number, task: string) => {
    const prospect = prospects.find((p) => p.id === prospectId);
    if (!prospect) return;

    const resultData = await generateSingleTask(prospect, task);
    if (resultData) {
      setProspects((prevProspects) =>
        prevProspects.map((p) => {
          if (p.id === prospectId) {
            return { ...p, [task]: resultData.result };
          }
          return p;
        })
      );
      toast.success(`'${task}' for ${prospect['Prospect Name']} complete!`);
    }
  };

  const handleGenerateAll = async () => {
    const tasks = columns.filter((c) => c.type === 'ai-task');
    if (tasks.length === 0) {
      toast.info('Add a custom AI column first to define a task.');
      return;
    }

    const generationPromises = prospects.flatMap((prospect) =>
      tasks.map((task) => generateSingleTask(prospect, task.name))
    );

    const results = await Promise.all(generationPromises);
    const validResults = results.filter(
      (r): r is { prospectId: number; task: string; result: string } =>
        r !== null
    );

    if (validResults.length > 0) {
      setProspects((currentProspects) => {
        const newProspectsMap = new Map(
          currentProspects.map((p) => [p.id, { ...p }])
        );
        validResults.forEach(({ prospectId, task, result }) => {
          if (newProspectsMap.has(prospectId)) {
            const prospect = newProspectsMap.get(prospectId)!;
            prospect[task] = result;
          }
        });
        return Array.from(newProspectsMap.values());
      });
      toast.success('Batch generation complete!');
    }
  };

  return (
    <div className="p-4 sm:p-6 lg:p-8">
      <Card>
        <CardHeader>
          <CardTitle>Generate Personalized Outreach</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  {columns.map((col) => (
                    <TableHead key={col.name}>{col.name}</TableHead>
                  ))}
                  <TableHead>Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {prospects.map((prospect) => (
                  <TableRow key={prospect.id}>
                    {columns.map((col) => (
                      <TableCell key={col.name} className="min-w-[200px]">
                        <Input
                          value={prospect[col.name] || ''}
                          onChange={(e) =>
                            handleInputChange(e, prospect.id, col.name)
                          }
                          placeholder={col.name}
                        />
                      </TableCell>
                    ))}
                    <TableCell className="flex items-center space-x-2">
                      {columns
                        .filter((c) => c.type === 'ai-task')
                        .map((task) => (
                          <Button
                            key={task.name}
                            size="sm"
                            onClick={() => handleGenerate(prospect.id, task.name)}
                            disabled={generating[`${prospect.id}-${task.name}`]}
                          >
                            {generating[`${prospect.id}-${task.name}`]
                              ? 'Generating...'
                              : `Run: ${
                                  task.name.length > 15
                                    ? `${task.name.slice(0, 15)}...`
                                    : task.name
                                }`}
                          </Button>
                        ))}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
          <div className="mt-4 flex flex-col sm:flex-row items-center gap-2">
            <div className="flex w-full sm:w-auto">
              <Input
                placeholder="New AI Task (e.g., Write an email)"
                value={newColumnName}
                onChange={(e) => setNewColumnName(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleAddColumn()}
              />
              <Button onClick={handleAddColumn} className="ml-2">
                Add Column
              </Button>
            </div>
            <Button
              onClick={handleAddProspect}
              variant="outline"
              className="w-full sm:w-auto"
            >
              Add Prospect
            </Button>
            <Button
              onClick={handleGenerateAll}
              className="w-full sm:w-auto mt-2 sm:mt-0"
            >
              Generate All
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
