import { Router } from 'express';
import { randomUUID } from 'node:crypto';

const router = Router();
const books = new Map();

const FIELDS = ['name', 'author', 'year', 'available'];

function validate(body, { requireAll }) {
  if (body === null || typeof body !== 'object' || Array.isArray(body)) {
    return ['Request body must be a JSON object'];
  }

  const errors = [];

  for (const field of FIELDS) {
    const value = body[field];

    if (value === undefined) {
      if (requireAll) errors.push(`"${field}" is required`);
      continue;
    }

    if (field === 'available') {
      if (!Number.isInteger(value) || value < 0) {
        errors.push('"available" must be a non-negative integer');
      }
    } else if (typeof value !== 'string' || value.trim() === '') {
      errors.push(`"${field}" must be a non-empty string`);
    }
  }

  if (!requireAll && FIELDS.every((field) => body[field] === undefined)) {
    errors.push(`At least one of ${FIELDS.join(', ')} is required`);
  }

  return errors;
}

function pick(body) {
  return Object.fromEntries(FIELDS.filter((f) => body[f] !== undefined).map((f) => [f, body[f]]));
}

function findBook(req, res, next) {
  const book = books.get(req.params.id);
  if (!book) {
    return res.status(404).json({ error: `Book not found: ${req.params.id}` });
  }
  req.book = book;
  next();
}

// Add book to library
router.post('/', (req, res) => {
  const errors = validate(req.body, { requireAll: true });
  if (errors.length) {
    return res.status(400).json({ error: 'Validation failed', details: errors });
  }

  const book = { id: randomUUID(), ...pick(req.body) };
  books.set(book.id, book);
  res.status(201).json(book);
});

// List all books in the library
router.get('/', (req, res) => {
  res.json([...books.values()]);
});

// Get book by id
router.get('/:id', findBook, (req, res) => {
  res.json(req.book);
});

// Update book information
router.put('/:id', findBook, (req, res) => {
  const errors = validate(req.body, { requireAll: false });
  if (errors.length) {
    return res.status(400).json({ error: 'Validation failed', details: errors });
  }

  const updated = { ...req.book, ...pick(req.body) };
  books.set(updated.id, updated);
  res.json(updated);
});

// Remove book from library
router.delete('/:id', findBook, (req, res) => {
  books.delete(req.book.id);
  res.status(204).end();
});

export default router;