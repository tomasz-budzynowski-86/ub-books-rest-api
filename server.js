import express from 'express';
import booksRouter from './routes/items.js';

const app = express();
const PORT = process.env.PORT || 3000;

app.use((req, res, next) => {
  const start = process.hrtime.bigint();
  res.on('finish', () => {
    const ms = Number(process.hrtime.bigint() - start) / 1e6;
    console.log(
      `${new Date().toISOString()} ${req.method} ${req.originalUrl} ${res.statusCode} ${ms.toFixed(1)}ms`
    );
  });
  next();
});

app.use(express.json({ strict: false }));

app.use('/books', booksRouter);

app.use((req, res) => {
  res.status(404).json({ error: `Route not found: ${req.method} ${req.originalUrl}` });
});

// Catches anything not handled in routes, including body parser errors
app.use((err, req, res, next) => {
  if (res.headersSent) {
    return next(err);
  }

  if (!(err.status >= 400 && err.status < 500)) {
    console.error(err);
    return res.status(500).json({ error: 'Internal server error' });
  }

  const error = err.type === 'entity.parse.failed' ? 'Invalid JSON body' : err.message;
  res.status(err.status).json({ error });
});

app.listen(PORT, () => {
  console.log(`Library API listening on http://localhost:${PORT}`);
});
