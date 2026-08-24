import { Component, OnInit, Input, OnChanges, SimpleChanges } from '@angular/core';
import { CommonModule } from '@angular/common';
import { TaskService } from '../../services/task.service';
import { Task } from '../../models/task.model';

@Component({
  selector: 'app-task-list',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './task-list.component.html',
  styleUrl: './task-list.component.css'
})
export class TaskListComponent implements OnInit, OnChanges {
  @Input() refreshTrigger = 0;
  tasks: Task[] = [];
  loading = true;
  error = '';

  constructor(private taskService: TaskService) {}

  ngOnInit(): void {
    this.loadTasks();
  }

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['refreshTrigger'] && !changes['refreshTrigger'].firstChange) {
      this.loadTasks();
    }
  }

  loadTasks(): void {
    this.loading = true;
    this.taskService.getTasks().subscribe({
      next: (tasks) => {
        this.tasks = tasks;
        this.loading = false;
      },
      error: (err) => {
        this.error = 'Erreur lors du chargement des tâches';
        this.loading = false;
        console.error(err);
      }
    });
  }

  toggleStatus(task: Task): void {
    const nextStatus: Record<string, string> = {
      'pending': 'in_progress',
      'in_progress': 'completed',
      'completed': 'pending'
    };
    const updated = { ...task, status: nextStatus[task.status] as Task['status'] };
    this.taskService.updateTask(task.id!, updated).subscribe({
      next: () => this.loadTasks(),
      error: (err) => console.error(err)
    });
  }

  deleteTask(id: number): void {
    if (confirm('Supprimer cette tâche ?')) {
      this.taskService.deleteTask(id).subscribe({
        next: () => this.loadTasks(),
        error: (err) => console.error(err)
      });
    }
  }

  getStatusLabel(status: string): string {
    const labels: Record<string, string> = {
      'pending': 'À faire',
      'in_progress': 'En cours',
      'completed': 'Terminée'
    };
    return labels[status] || status;
  }
}
