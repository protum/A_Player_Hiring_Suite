import { useEffect, useState } from 'react';
import { idealTeamPlayerAPI, candidatesAPI } from '@/services/api';
import type {
  Candidate,
  IdealTeamPlayerAssessment,
  IdealTeamPlayerQuestions,
} from '@/types';
import { Plus } from 'lucide-react';

const VIRTUE_LABELS: Record<string, string> = {
  humble: 'Humble',
  hungry: 'Hungry',
  smart: 'Smart (People Smart)',
};

export default function IdealTeamPlayer() {
  const [assessments, setAssessments] = useState<IdealTeamPlayerAssessment[]>([]);
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [loading, setLoading] = useState(true);

  // New assessment form state
  const [showForm, setShowForm] = useState(false);
  const [questions, setQuestions] = useState<IdealTeamPlayerQuestions | null>(null);
  const [candidateId, setCandidateId] = useState('');
  const [assessmentType, setAssessmentType] = useState('interview');
  const [assessorName, setAssessorName] = useState('');
  const [notes, setNotes] = useState('');
  const [ratings, setRatings] = useState<Record<string, number>>({});
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [assessmentData, candidateData] = await Promise.all([
        idealTeamPlayerAPI.list(),
        candidatesAPI.list(),
      ]);
      setAssessments(assessmentData);
      setCandidates(candidateData);
    } catch (error) {
      console.error('Error loading assessments:', error);
    } finally {
      setLoading(false);
    }
  };

  const openForm = async () => {
    if (!questions) {
      try {
        const q = await idealTeamPlayerAPI.getQuestions();
        setQuestions(q);
      } catch (error) {
        console.error('Error loading questions:', error);
        return;
      }
    }
    setShowForm(true);
  };

  const setRating = (questionId: string, value: number) => {
    setRatings((prev) => ({ ...prev, [questionId]: value }));
  };

  const answeredCount = questions
    ? Object.values(questions).flat().filter((q) => ratings[q.id]).length
    : 0;
  const totalCount = questions ? Object.values(questions).flat().length : 0;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!questions || !candidateId) return;

    const virtue_ratings = Object.entries(questions).flatMap(([virtue, qs]) =>
      qs
        .filter((q) => ratings[q.id])
        .map((q) => ({
          virtue,
          question_id: q.id,
          question_text: q.text,
          response_value: ratings[q.id],
        }))
    );

    setSubmitting(true);
    try {
      await idealTeamPlayerAPI.create({
        candidate_id: candidateId,
        assessment_type: assessmentType,
        assessor_name: assessorName || undefined,
        notes: notes || undefined,
        virtue_ratings,
      });
      setShowForm(false);
      setRatings({});
      setCandidateId('');
      setAssessorName('');
      setNotes('');
      await loadData();
    } catch (error) {
      console.error('Error creating assessment:', error);
    } finally {
      setSubmitting(false);
    }
  };

  const getCategoryColor = (category?: string) => {
    const colors: Record<string, string> = {
      ideal_team_player: 'bg-green-100 text-green-800',
      accidental_mess_maker: 'bg-yellow-100 text-yellow-800',
      lovable_slacker: 'bg-blue-100 text-blue-800',
      skillful_politician: 'bg-red-100 text-red-800',
      pawn: 'bg-gray-100 text-gray-800',
      bulldozer: 'bg-red-100 text-red-800',
      charmer: 'bg-purple-100 text-purple-800',
      ideal_mismatch: 'bg-red-100 text-red-800',
    };
    return colors[category || ''] || 'bg-gray-100 text-gray-800';
  };

  const getCategoryLabel = (category?: string) => {
    const labels: Record<string, string> = {
      ideal_team_player: 'Ideal Team Player',
      accidental_mess_maker: 'Accidental Mess-Maker',
      lovable_slacker: 'Lovable Slacker',
      skillful_politician: 'Skillful Politician',
      pawn: 'Pawn',
      bulldozer: 'Bulldozer',
      charmer: 'Charmer',
      ideal_mismatch: 'Ideal Mismatch',
    };
    return labels[category || ''] || 'Unknown';
  };

  const candidateName = (id: string) => {
    const c = candidates.find((cand) => cand.id === id);
    return c ? `${c.first_name} ${c.last_name}` : 'Unknown candidate';
  };

  return (
    <div>
      <div className="mb-6 flex justify-between items-start">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">
            Ideal Team Player Assessment
          </h1>
          <p className="mt-2 text-gray-600">
            Based on Patrick Lencioni's three virtues: Humble, Hungry, and Smart
          </p>
        </div>
        <button onClick={openForm} className="btn btn-primary flex items-center gap-2">
          <Plus className="h-4 w-4" />
          New Assessment
        </button>
      </div>

      <div className="card mb-6">
        <h2 className="text-lg font-semibold mb-4">The Three Virtues</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 bg-blue-50 rounded-md">
            <h3 className="font-medium text-blue-900">Humble</h3>
            <p className="text-sm text-blue-700 mt-1">
              Lacks excessive ego, shares credit, defines success collectively
            </p>
          </div>
          <div className="p-4 bg-green-50 rounded-md">
            <h3 className="font-medium text-green-900">Hungry</h3>
            <p className="text-sm text-green-700 mt-1">
              Self-motivated, diligent, always looking to do more
            </p>
          </div>
          <div className="p-4 bg-purple-50 rounded-md">
            <h3 className="font-medium text-purple-900">Smart (People Smart)</h3>
            <p className="text-sm text-purple-700 mt-1">
              Has common sense about people and good emotional intelligence
            </p>
          </div>
        </div>
      </div>

      {showForm && questions && (
        <div className="card mb-6">
          <h2 className="text-lg font-semibold mb-4">New Ideal Team Player Assessment</h2>
          <form onSubmit={handleSubmit}>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Candidate *</label>
                <select
                  required
                  value={candidateId}
                  onChange={(e) => setCandidateId(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="">Select candidate...</option>
                  {candidates.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.first_name} {c.last_name}
                    </option>
                  ))}
                </select>
                {candidates.length === 0 && (
                  <p className="text-xs text-amber-600 mt-1">
                    No candidates yet - add one on the Candidates page first.
                  </p>
                )}
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Assessment Type</label>
                <select
                  value={assessmentType}
                  onChange={(e) => setAssessmentType(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="interview">Interview</option>
                  <option value="self">Self</option>
                  <option value="observer">Observer</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Assessor Name</label>
                <input
                  type="text"
                  value={assessorName}
                  onChange={(e) => setAssessorName(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              </div>
            </div>

            <p className="text-sm text-gray-500 mb-4">
              Rate each statement from 1 (rarely true) to 5 (consistently true).
              Progress: {answeredCount}/{totalCount}
            </p>

            {Object.entries(questions).map(([virtue, qs]) => (
              <div key={virtue} className="mb-6">
                <h3 className="font-semibold text-gray-900 mb-2">{VIRTUE_LABELS[virtue]}</h3>
                <div className="space-y-2">
                  {qs.map((q) => (
                    <div
                      key={q.id}
                      className="flex items-center justify-between gap-4 p-2 rounded hover:bg-gray-50"
                    >
                      <span className="text-sm text-gray-700 flex-1">{q.text}</span>
                      <select
                        value={ratings[q.id] || ''}
                        onChange={(e) => setRating(q.id, Number(e.target.value))}
                        className="w-20 px-2 py-1 border border-gray-300 rounded-md text-sm"
                      >
                        <option value="">-</option>
                        {[1, 2, 3, 4, 5].map((v) => (
                          <option key={v} value={v}>{v}</option>
                        ))}
                      </select>
                    </div>
                  ))}
                </div>
              </div>
            ))}

            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-1">Notes</label>
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                rows={3}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>

            <div className="flex gap-3">
              <button
                type="submit"
                disabled={submitting || !candidateId || answeredCount === 0}
                className="btn btn-primary"
              >
                {submitting ? 'Saving...' : 'Save Assessment'}
              </button>
              <button type="button" onClick={() => setShowForm(false)} className="btn btn-secondary">
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {loading ? (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {assessments.map((assessment) => (
            <div key={assessment.id} className="card">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <div className="flex items-center gap-3">
                    <h3 className="text-lg font-semibold">
                      {candidateName(assessment.candidate_id)}
                    </h3>
                    <span
                      className={`px-3 py-1 rounded-full text-sm ${getCategoryColor(
                        assessment.category
                      )}`}
                    >
                      {getCategoryLabel(assessment.category)}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mt-1">
                    {assessment.assessment_type.toUpperCase()} assessment -{' '}
                    {new Date(assessment.assessment_date).toLocaleDateString()}
                  </p>
                  {assessment.assessor_name && (
                    <p className="text-sm text-gray-600">
                      Assessor: {assessment.assessor_name}
                    </p>
                  )}
                </div>
                <div className="text-right">
                  <div className="text-2xl font-bold text-primary-600">
                    {assessment.overall_score.toFixed(2)}
                  </div>
                  <div className="text-sm text-gray-500">out of 5.0</div>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div className="p-3 bg-blue-50 rounded">
                  <div className="text-sm font-medium text-gray-700">Humble</div>
                  <div className="text-xl font-bold text-blue-600">
                    {assessment.humble_score.toFixed(2)}
                  </div>
                </div>
                <div className="p-3 bg-green-50 rounded">
                  <div className="text-sm font-medium text-gray-700">Hungry</div>
                  <div className="text-xl font-bold text-green-600">
                    {assessment.hungry_score.toFixed(2)}
                  </div>
                </div>
                <div className="p-3 bg-purple-50 rounded">
                  <div className="text-sm font-medium text-gray-700">Smart</div>
                  <div className="text-xl font-bold text-purple-600">
                    {assessment.smart_score.toFixed(2)}
                  </div>
                </div>
              </div>

              {assessment.notes && (
                <div className="mt-4 pt-4 border-t border-gray-200">
                  <p className="text-sm text-gray-600">{assessment.notes}</p>
                </div>
              )}
            </div>
          ))}
          {assessments.length === 0 && (
            <div className="card text-center py-12">
              <p className="text-gray-500 mb-4">
                No Ideal Team Player assessments yet.
              </p>
              <p className="text-sm text-gray-400">
                Create assessments to evaluate candidates across the three key
                virtues: humble, hungry, and smart.
              </p>
            </div>
          )}
        </div>
      )}

      <div className="mt-6 card bg-blue-50 border-blue-200">
        <h3 className="text-sm font-semibold text-blue-900 mb-2">
          About the Ideal Team Player Framework
        </h3>
        <p className="text-sm text-blue-800">
          Based on Patrick Lencioni's research, the Ideal Team Player possesses three
          essential virtues. Candidates strong in all three make exceptional team
          members, while those lacking one or more create predictable challenges.
        </p>
      </div>
    </div>
  );
}
