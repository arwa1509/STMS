const mongoose = require('mongoose');

const MatchSchema = new mongoose.Schema({
  tournament: { type: mongoose.Schema.Types.ObjectId, ref: 'Tournament' },
  teamA: { type: mongoose.Schema.Types.ObjectId, ref: 'Team' },
  teamB: { type: mongoose.Schema.Types.ObjectId, ref: 'Team' },
  datetime: Date,
  venue: String,
  score: { teamA: { type: Number, default: 0 }, teamB: { type: Number, default: 0 } },
  status: { type: String, enum: ['scheduled','live','finished'], default: 'scheduled' },
  resultPublished: { type: Boolean, default: false }
});

module.exports = mongoose.model('Match', MatchSchema);
