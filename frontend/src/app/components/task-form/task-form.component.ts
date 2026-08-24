import { Component, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { TaskService } from '../../services/task.service';
import { Task } from '../../models/task.model';

@Component({
  selector: 'app-task-form',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './task-form.component.html',
  styleUrl: './task-form.component.css'
})
export class TaskFormComponent {
  @Output() taskCreated = new EventEmitter<void>();

  title = '';
  description = '';
  status: Task['status'] = 'pending';
  submitting = false;
  error = '';

  constructor(private taskService: TaskService) {}

  onSubmit(): void {
    if (!this.title.trim()) {
      this.error = 'Le titre est obligatoire';
      return;
    }
    this.submitting = true;
    this.error = '';
    this.taskService.createTask({
      title: this.title.trim(),
      description: this.description.trim(),
      status: this.status
    }).subscribe({
      next: () => {
        this.title = '';
        this.description = '';
        this.status = 'pending';
        this.submitting = false;
        this.taskCreated.emit();
      },
      error: (err) => {
        this.error = 'Erreur lors de la création';
        this.submitting = false;
        console.error(err);
      }
    });
  }
}
