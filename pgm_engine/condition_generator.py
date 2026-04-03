class ConditionBasedGenerator:
    """
    Explainable Rule-Based Logic Engine (XAI) that dynamically writes 
    cover letters based directly on extracted numeric variables.
    Provides complete visible traceability for its decisions.
    """
    
    def generate_letter(self, 
                        skills_matched: list[str], 
                        skills_missing: list[str], 
                        experience_years: float, 
                        domain_match: float,
                        match_score: float) -> dict:
        
        # Calculate Skill Match %
        total_skills = len(skills_matched) + len(skills_missing)
        skill_match_pct = round((len(skills_matched) / total_skills) * 100) if total_skills > 0 else 100
        
        # 1. Determine Dynamic Tone
        tone = ""
        tone_reason = ""
        if match_score >= 80:
            tone = "Confident"
            tone_reason = f"High algorithmic match score ({match_score}%)"
        elif match_score >= 50:
            tone = "Balanced"
            tone_reason = f"Moderate algorithmic match score ({match_score}%)"
        else:
            tone = "Learning-Oriented"
            tone_reason = f"Low algorithmic match score ({match_score}%)"
            
        # 2. Determine Dynamic Structure
        structure = ""
        structure_reason = ""
        if skill_match_pct == 100:
            structure = "AggressivePitch"
            structure_reason = f"Perfect skill alignment ({skill_match_pct}%)"
        elif experience_years < 2.0:
            structure = "GrowthFocused"
            structure_reason = f"Low experience ({experience_years} years) prioritizing adaptability"
        else:
            structure = "StandardProfessional"
            structure_reason = f"Moderate experience ({experience_years} years) driving standard templates"
            
        # 3. Document Logic Traces
        traces = []
        if match_score >= 80:
            traces.append("✔ High Match Score → Confident Tone")
        elif match_score < 50:
            traces.append("✔ Baseline Match Score → Learning/Humble Tone")
            
        if skill_match_pct == 100:
            traces.append("✔ Absolute Skill Match → Aggressive pitch enabled")
            
        if experience_years < 2.0:
            traces.append("✔ Entry Experience → Emphasizing adaptability over architecture")
        else:
            traces.append("✔ Demonstrated Experience → Emphasizing professional milestones")
            
        if domain_match > 0.6:
            traces.append("✔ Strong Domain Match → Focus on seamless industry onboarding")
        else:
            traces.append("✔ Transitionary Domain → Abstracting generic engineering standards")

        # 4. Generate Text dynamically based on determined Tone and Structure
        intro = self._generate_intro(tone)
        skills_block = self._generate_skills_block(structure, skills_matched, experience_years)
        gap_block = self._generate_gap_block(structure, skills_missing, domain_match > 0.6)
        conclusion = self._generate_conclusion(tone)
        
        # Assemble Final Letter
        letter = f"Dear Hiring Manager,\n\n"
        letter += f"{intro}\n\n"
        letter += f"{skills_block}\n\n"
        letter += f"{gap_block}\n\n"
        letter += f"{conclusion}\n\n"
        letter += "Sincerely,\n[Your Name]"
        
        return {
            "cover_letter": letter,
            "tone_selected": tone,
            "tone_reason": tone_reason,
            "structure_selected": structure,
            "structure_reason": structure_reason,
            "skill_match_pct": skill_match_pct,
            "logic_traces": traces
        }

    def _generate_intro(self, tone: str) -> str:
        if tone == "Confident":
            return "I am submitting my application with absolute confidence that my technical skills uniquely position me to overdeliver on the responsibilities of this role."
        elif tone == "Balanced":
            return "I am very pleased to submit my application for this role. I believe my background strongly correlates with the primary duties of your open position."
        else: # Learning-Oriented
            return "I am enthusiastically writing to express my profound interest in joining your team, specifically due to the incredible learning opportunities your engineering culture presents."

    def _generate_skills_block(self, structure: str, skills_matched: list[str], experience_years: float) -> str:
        if not skills_matched:
            return "While I am pivoting toward new technologies, my foundational understanding of software development allows me to master new languages swiftly."
        
        skill_str = ", ".join(skills_matched[:4])
        
        if structure == "AggressivePitch":
            return f"As evident in my application, I have demonstrated distinct mastery over {skill_str}. Over the past {experience_years} years, I have aggressively leveraged these tools to ship seamless production code independently."
        elif structure == "StandardProfessional":
            return f"Throughout my {experience_years} years of professional tenure, I have consistently driven technical solutions utilizing {skill_str}. I am highly capable of anchoring technical tasks across these stacks."
        else: # GrowthFocused
            return f"During my academic coursework and internships, I developed rigorous, practical exposure strictly working in {skill_str}. I pride myself on execution and am actively seeking environments to push my capabilities further."

    def _generate_gap_block(self, structure: str, skills_missing: list[str], has_strong_domain: bool) -> str:
        para = ""
        
        if skills_missing:
            miss_str = ", ".join(skills_missing[:2])
            if structure == "AggressivePitch":
                para += f"While my immediate hands-on time with {miss_str} is fresh, my architectural knowledge guarantees I will write flawless code in them within weeks. "
            elif structure == "StandardProfessional":
                para += f"I recognize that {miss_str} are required variables for this role, and I am currently bridgeing those specific gaps through offline upskilling. "
            else: # GrowthFocused
                para += f"I am deeply committed to a learning-oriented mindset, making mastering {miss_str} my top priority to ensure I deliver value gracefully and reliably. "
        else:
            para += "As I already meet every core foundational requirement requested, I anticipate virtually no onboarding friction to provide immediate value. "
            
        if has_strong_domain:
            para += "Furthermore, my background heavily aligns with your specific industry vertical, allowing me to understand implicit user needs."
        else:
            para += "Although actively transitioning into your industry vertical, my technical expertise bridges standard domain logic seamlessly."
            
        return para

    def _generate_conclusion(self, tone: str) -> str:
        if tone == "Confident":
            return "I eagerly anticipate an opportunity to discuss how my distinct capabilities will drive your product forward."
        elif tone == "Balanced":
            return "I look forward to discussing the possibility of contributing to your team's success."
        else: # Learning-Oriented
            return "Thank you immensely for your time and professional consideration."
