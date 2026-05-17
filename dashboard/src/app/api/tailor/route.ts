import { NextResponse } from 'next/server';
import { GoogleGenerativeAI } from '@google/generative-ai';
import fs from 'fs/promises';
import path from 'path';

const genAI = new GoogleGenerativeAI(process.env.GOOGLE_GENERATIVE_AI_API_KEY || '');

export async function POST(request: Request) {
  try {
    const { jobTitle, company, jobDescription } = await request.json();
    
    if (!process.env.GOOGLE_GENERATIVE_AI_API_KEY) {
      return NextResponse.json({ error: 'Gemini API key not configured' }, { status: 500 });
    }

    // Load Master CV
    const cvPath = path.join(process.cwd(), '..', 'master_cv.md');
    const masterCV = await fs.readFile(cvPath, 'utf-8');

    const model = genAI.getGenerativeModel({ model: 'gemini-1.5-flash' });

    const prompt = `
      You are an expert career coach in the Netherlands specializing in the "Marketing Technologist" niche.
      I will provide you with my "Master CV" and a "Job Description".
      Your task is to rewrite my CV for ${company} to highlight my unique value proposition:
      "A Software Engineer (BSc) who uses technical depth to master Low-code/No-code (Make.com, n8n), AI-assisted design, and WordPress for high-impact Content Strategy (MA)."

      STRICT GUIDELINES:
      1. POSITIONING: Do not present me as a "pure" Software Engineer. Present me as a "Technical Marketing & Automation Specialist" who bridges the gap between IT and Marketing.
      2. KEYWORDS: Emphasize "Make.com", "n8n", "AI Automation", "WordPress", and "Human-in-the-loop AI" if the job even slightly relates.
      3. EDUCATION: Highlight the MA in Content & Media Strategy at NHL Stenden as the "current focus" and the BSc in Software Engineering as the "technical foundation".
      4. COVER LETTER: Write a 1-paragraph cover letter that focuses on how my technical background allows me to automate their marketing/content workflows more efficiently than a traditional marketeer.

      JOB TITLE: ${jobTitle}
      COMPANY: ${company}
      
      JOB DESCRIPTION:
      ${jobDescription}

      MASTER CV:
      ${masterCV}
    `;

    const result = await model.generateContent(prompt);
    const response = await result.response;
    const text = response.text();

    return NextResponse.json({ tailoredContent: text });
  } catch (error: any) {
    console.error('Tailoring error:', error);
    return NextResponse.json({ error: error.message }, { status: 500 });
  }
}
