import { NextResponse } from 'next/server';
import fs from 'fs/promises';
import path from 'path';

export async function GET() {
  try {
    // Relative to the project root or absolute path
    const dataPath = path.join(process.cwd(), '..', 'data', 'scraped_jobs.json');
    const fileContent = await fs.readFile(dataPath, 'utf-8');
    const jobs = JSON.parse(fileContent);
    
    return NextResponse.json(jobs);
  } catch (error) {
    console.error('Error loading jobs:', error);
    return NextResponse.json({ error: 'Failed to load jobs' }, { status: 500 });
  }
}
