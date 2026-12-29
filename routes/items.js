import { Router } from 'express';
import { randomUUID } from 'node:crypto';

const router = Router();
const books = new Map();

const RULES = {
  name: { isValid: isNonEmptyString, message: 'must be a non-empty string' },
  author: { isValid: isNonEmptyString, message: 'must be a non-empty string' },
  year: { isValid: isNonEmptyString, message: 'must be a non-empty string' },
  available: { isValid: isNonNegativeInteger, message: 'must be a non-negative integer' },
};
const FIELDS = Object.keys(RULES);

function isNonEmptyString(value) {
  return typeof value === 'string' && value.trim() !== '';
}

function isNonNegativeInteger(value) {
  return Number.isInteger(value) && value >= 0;
}

function validate(body, { requireAll }) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return ['Request body must be a JSON object'];
  }

  const errors = FIELDS.flatMap((field) => {
    const value = body[field];
    if (value === undefined) {
      return requireAll ? [`"${field}" is required`] : [];
    }
    return RULES[field].isValid(value) ? [] : [`"${field}" ${RULES[field].message}`];
  });

  if (!requireAll && FIELDS.every((field) => body[field] === undefined)) {
    errors.push(`At least one of ${FIELDS.join(', ')} is required`);
  }

  return errors;
}

function validateBody(options) {
  return (req, res, next) => {
    const errors = validate(req.body, options);
    if (errors.length) {
      return res.status(400).json({ error: 'Validation failed', details: errors });
    }
    next();
  };
}

function pickFields(body) {
  return Object.fromEntries(FIELDS.filter((field) => body[field] !== undefined).map((field) => [field, body[field]]));
}

function findBook(req, res, next) {
  const book = books.get(req.params.id);
  if (!book) {
    return res.status(404).json({ error: `Book not found: ${req.params.id}` });
  }
  req.book = book;
  next();
}

function methodNotAllowed(allow) {
  return (req, res) => {
    res.set('Allow', allow);
    if (req.method === 'OPTIONS') {
      return res.end();
    }
    res.status(405).json({ error: `Method not allowed: ${req.method} ${req.originalUrl}` });
  };
}

router
  .route('/')
  // List all books in the library
  .get((req, res) => {
    res.json([...books.values()]);
  })
  // Add book to library
  .post(validateBody({ requireAll: true }), (req, res) => {
    const book = { id: randomUUID(), ...pickFields(req.body) };
    books.set(book.id, book);
    res.status(201).json(book);
  })
  .all(methodNotAllowed('GET, POST'));

router
  .route('/:id')
  // Get book by id
  .get(findBook, (req, res) => {
    res.json(req.book);
  })
  // Update book information
  .put(findBook, validateBody({ requireAll: false }), (req, res) => {
    const updated = { ...req.book, ...pickFields(req.body) };
    books.set(updated.id, updated);
    res.json(updated);
  })
  // Remove book from library
  .delete(findBook, (req, res) => {
    books.delete(req.book.id);
    res.status(204).end();
  })
  .all(methodNotAllowed('GET, PUT, DELETE'));

export default router;
