const express = require('express');
const http = require('http');
const { Server } = require('socket.io');
const mongoose = require('mongoose');
const cors = require('cors');
require('dotenv').config();

const authRoutes = require('./routes/auth');
const matchRoutes = require('./routes/match');
const tournamentRoutes = require('./routes/tournament');
const teamRoutes = require('./routes/team');
const leaderboardRoutes = require('./routes/leaderboard');

const app = express();
app.use(cors());
app.use(express.json());

app.use('/api/auth', authRoutes);
app.use('/api/matches', matchRoutes);
app.use('/api/tournaments', tournamentRoutes);
app.use('/api/teams', teamRoutes);
app.use('/api/leaderboard', leaderboardRoutes);

// DB
const MONGO = process.env.MONGO_URI || 'mongodb://localhost:27017/sports';
mongoose.connect(MONGO, { useNewUrlParser: true, useUnifiedTopology: true })
  .then(()=>console.log('Mongo connected'))
  .catch(err=>console.error('Mongo err', err));

// Sockets
const server = http.createServer(app);
const io = new Server(server, { cors: { origin: '*' } });
app.set('io', io);

io.on('connection', socket => {
  console.log('socket connected', socket.id);
  socket.on('join_tournament', tid => socket.join(`tournament_${tid}`));
  socket.on('leave_tournament', tid => socket.leave(`tournament_${tid}`));
  socket.on('disconnect', () => console.log('dc', socket.id));
});

// Start only if run directly (not during test)
if (require.main === module) {
  const PORT = process.env.PORT || 4000;
  server.listen(PORT, () => console.log(`Server listening on ${PORT}`));
}

module.exports = app;
