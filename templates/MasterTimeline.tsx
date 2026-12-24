import React from "react";
import { Sequence } from "remotion";
import { VerticalSafeZone } from "./VerticalSafeZone";
import { TypewriterOpener } from "./TypewriterOpener";
import { BigNumberImpact } from "./BigNumberImpact";
import { CompareSplitCard } from "./CompareSplitCard";
import { BentoChecklist } from "./BentoChecklist";
import { ProgressBarCompare } from "./ProgressBarCompare";
import { QuoteOutroCard } from "./QuoteOutroCard";

export interface ShotEntry {
  id: string;
  card_type: string;
  start_frame: number;
  duration_frames: number;
  narration: string;
  chapter?: string;
  props?: Record<string, any>;
}

export const MasterTimeline: React.FC<{ shots: ShotEntry[]; coverHeadline: string }> = ({
  shots,
  coverHeadline,
}) => {
  return (
    <>
      {shots.map((shot) => {
        const pr = shot.props ?? {};
        let node: React.ReactNode = <TypewriterOpener headline={coverHeadline} subline={shot.narration} />;
        if (shot.card_type === "big_number") {
          node = <BigNumberImpact label={pr.label ?? "核心变化"} targetNumber={Number(pr.targetNumber ?? 22.1)} prefix={pr.prefix ?? "-"} suffix={pr.suffix ?? "%"} sourceNote={pr.sourceNote ?? "公开实测"} />;
        } else if (shot.card_type === "cross_out" || shot.card_type === "side_pair") {
          node = <CompareSplitCard title={pr.title ?? "误区 vs 真相"} oldLabel={pr.oldLabel ?? "常见误区"} oldItems={pr.oldItems ?? []} newLabel={pr.newLabel ?? "真实结论"} newItems={pr.newItems ?? []} verdict={pr.verdict} />;
        } else if (shot.card_type === "bento_checklist") {
          node = <BentoChecklist title={pr.title ?? "明天必测 3 项"} items={pr.items ?? []} />;
        } else if (shot.card_type === "dynamic_bidding_bars") {
          node = <ProgressBarCompare title={pr.title ?? "同题对照"} source={pr.source ?? ""} rows={pr.rows ?? []} />;
        } else if (shot.card_type === "quote_draw") {
          node = <QuoteOutroCard quote={pr.quote ?? shot.narration} cta={pr.cta ?? "评论区聊聊你的判断"} />;
        }
        return (
          <Sequence key={shot.id} from={shot.start_frame} durationInFrames={shot.duration_frames}>
            <VerticalSafeZone chapterLabel={shot.chapter} subtitleText={shot.narration} coverHeadline={shot.start_frame === 0 ? coverHeadline : undefined}>
              {node}
            </VerticalSafeZone>
          </Sequence>
        );
      })}
    </>
  );
};
