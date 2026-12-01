import { useEffect, useState } from 'react';
import { coreValuesAPI, candidatesAPI } from '@/services/api';
import type {
  Candidate,
  CoreValuesAssessment,
  CoreValuesQuestions,
} from '@/types';
import { Plus } from 'lucide-react';

const VALUE_LABELS: Record<string, string> = {
  personal_growth: 'Personal Growth',
  harmonious_relationships: 'Harmonious Relationships',
  problem_solving: 'Problem Solving',
  positive_impact: 'Positive Impact',
  financial_stewardship: 'Financial Stewardship',
};

export default function CoreValues() {
  const [assessments, setAssessments] = useState<CoreValuesAssessment[]>([]);
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [loading, setLoading] = useState(true);

  // New assessment form state
  const [showForm, setShowForm] = useState(false);
  const [questions, setQuestions] = useState<CoreValuesQuestions | null>(null);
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
        coreValuesAPI.list(),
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
        const q = await coreValuesAPI.getQuestions();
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

    const value_ratings = Object.entries(questions).flatMap(([value, qs]) =>
      qs
        .filter((q) => ratings[q.id])
        .map((q) => ({
          value,
          question_id: q.id,
          question_text: q.text,
          response_value: ratings[q.id],
        }))
    );

    setSubmitting(true);
    try {
      await coreValuesAPI.create({
        candidate_id: candidateId,
        assessment_type: assessmentType,
        assessor_name: assessorName || undefined,
        notes: notes || undefined,
        value_ratings,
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

  const getAlignmentColor = (level?: string) => {
    const colors: Record<string, string> = {
      strong_fit: 'bg-green-100 text-green-800',
      good_fit: 'bg-blue-100 text-blue-800',
      partial_fit: 'bg-yellow-100 text-yellow-800',
      poor_fit: 'bg-red-100 text-red-800',
    };
    return colors[level || ''] || 'bg-gray-100 text-gray-800';
  };

  const getAlignmentLabel = (level?: string) => {
    const labels: Record<string, string> = {
      strong_fit: 'Strong Cultural Fit',
      good_fit: 'Good Cultural Fit',
      partial_fit: 'Partial Cultural Fit',
      poor_fit: 'Poor Cultural Fit',
    };
    return labels[level || ''] || 'Unknown';
  };

  const getRatingColor = (score: number) => {
    if (score >= 85) return 'text-green-600';
    if (score >= 70) return 'text-blue-600';
    if (score >= 50) return 'text-yellow-600';
    if (score >= 30) return 'text-orange-600';
    return 'text-red-600';
  };

  const candidateName = (id: string) => {
    const c = candidates.find((cand) => cand.id === id);
    return c ? `${c.first_name} ${c.last_name}` : 'Unknown candidate';
  };

  return (
    <div>
      <div className="mb-6 flex justify-between items-start">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Core Values Assessment</h1>
          <p className="mt-2 text-gray-600">
            Evaluate cultural fit based on organizational core values
          </p>
        </div>
        <button onClick={openForm} className="btn btn-primary flex items-center gap-2">
          <Plus className="h-4 w-4" />
          New Assessment
        </button>
      </div>

      <div className="card mb-6">
        <h2 className="text-lg font-semibold mb-4">Our Five Core Values</h2>
        <div className="space-y-3">
          <div className="p-4 bg-blue-50 rounded-md">
            <h3 className="font-medium text-blue-900">1. Personal Growth</h3>
            <p className="text-sm text-blue-700 mt-1">
              We pursue mastery, learn continuously, and improve our capabilities every
              day.
            </p>
          </div>
          <div className="p-4 bg-purple-50 rounded-md">
            <h3 className="font-medium text-purple-900">2. Harmonious Relationships</h3>
            <p className="text-sm text-purple-700 mt-1">
              We foster trust, communicate with respect, and collaborate effectively.
            </p>
          </div>
          <div className="p-4 bg-green-50 rounded-md">
            <h3 className="font-medium text-green-900">3. Problem Solving</h3>
            <p className="text-sm text-green-700 mt-1">
              We face challenges with clarity, creativity, and discipline, always fixing
              root causes.
            </p>
          </div>
          <div className="p-4 bg-orange-50 rounded-md">
            <h3 className="font-medium text-orange-900">4. Positive Impact</h3>
            <p className="text-sm text-orange-700 mt-1">
              We aim to elevate every person we serve - clients, colleagues, and
              communities.
            </p>
          </div>
          <div className="p-4 bg-indigo-50 rounded-md">
            <h3 className="font-medium text-indigo-900">5. Financial Stewardship</h3>
            <p className="text-sm text-indigo-700 mt-1">
              We create value, drive revenue, and build long-term financial strength.
            </p>
          </div>
        </div>
      </div>

      {showForm && questions && (
        <div className="card mb-6">
          <h2 className="text-lg font-semibold mb-4">New Core Values Assessment</h2>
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
                  <option value="behavioral">Behavioral</option>
                  <option value="reference">Reference</option>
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

            {Object.entries(questions).map(([value, qs]) => (
              <div key={value} className="mb-6">
                <h3 className="font-semibold text-gray-900 mb-2">{VALUE_LABELS[value]}</h3>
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
                      className={`px-3 py-1 rounded-full text-sm ${getAlignmentColor(
                        assessment.alignment_level
                      )}`}
                    >
                      {getAlignmentLabel(assessment.alignment_level)}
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
                  <div
                    className={`text-3xl font-bold ${getRatingColor(
                      assessment.overall_alignment_score
                    )}`}
                  >
                    {assessment.overall_alignment_score.toFixed(1)}
                  </div>
                  <div className="text-sm text-gray-500">out of 100</div>
                </div>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                <div className="text-center p-3 bg-blue-50 rounded">
                  <div className="text-xs font-medium text-gray-700">
                    Personal Growth
                  </div>
                  <div
                    className={`text-lg font-bold ${getRatingColor(
                      assessment.personal_growth_score
                    )}`}
                  >
                    {assessment.personal_growth_score.toFixed(1)}
                  </div>
                </div>
                <div className="text-center p-3 bg-purple-50 rounded">
                  <div className="text-xs font-medium text-gray-700">
                    Relationships
                  </div>
                  <div
                    className={`text-lg font-bold ${getRatingColor(
                      assessment.harmonious_relationships_score
                    )}`}
                  >
                    {assessment.harmonious_relationships_score.toFixed(1)}
                  </div>
                </div>
                <div className="text-center p-3 bg-green-50 rounded">
                  <div className="text-xs font-medium text-gray-700">
                    Problem Solving
                  </div>
                  <div
                    className={`text-lg font-bold ${getRatingColor(
                      assessment.problem_solving_score
                    )}`}
                  >
                    {assessment.problem_solving_score.toFixed(1)}
                  </div>
                </div>
                <div className="text-center p-3 bg-orange-50 rounded">
                  <div className="text-xs font-medium text-gray-700">
                    Positive Impact
                  </div>
                  <div
                    className={`text-lg font-bold ${getRatingColor(
                      assessment.positive_impact_score
                    )}`}
                  >
                    {assessment.positive_impact_score.toFixed(1)}
                  </div>
                </div>
                <div className="text-center p-3 bg-indigo-50 rounded">
                  <div className="text-xs font-medium text-gray-700">
                    Financial Stewardship
                  </div>
                  <div
                    className={`text-lg font-bold ${getRatingColor(
                      assessment.financial_stewardship_score
                    )}`}
                  >
                    {assessment.financial_stewardship_score.toFixed(1)}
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
              <p className="text-gray-500 mb-4">No Core Values assessments yet.</p>
              <p className="text-sm text-gray-400">
                Create assessments to evaluate how well candidates align with your
                organizational values.
              </p>
            </div>
          )}
        </div>
      )}

      <div className="mt-6 card bg-indigo-50 border-indigo-200">
        <h3 className="text-sm font-semibold text-indigo-900 mb-2">
          About Core Values Assessment
        </h3>
        <p className="text-sm text-indigo-800">
          Core Values assessment helps ensure cultural fit by evaluating candidates
          against your organization's fundamental principles. Strong alignment leads to
          better performance, higher retention, and stronger team cohesion.
        </p>
      </div>
    </div>
  );
}
