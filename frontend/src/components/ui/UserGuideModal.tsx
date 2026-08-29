import React from "react";
import { X, AlertTriangle, HelpCircle, ShieldCheck } from "lucide-react";

interface UserGuideModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const UserGuideModal: React.FC<UserGuideModalProps> = ({
  isOpen,
  onClose,
}) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl border border-slate-200 max-w-2xl w-full max-h-[90vh] overflow-y-auto shadow-2xl p-6 space-y-6">
        <div className="flex items-center justify-between pb-3 border-b border-slate-200">
          <div className="flex items-center gap-2 text-slate-900 font-bold text-base">
            <HelpCircle className="w-5 h-5 text-teal-600" />
            <span>PrimerScope 利用ガイド & 解析上の注意事項</span>
          </div>
          <button
            onClick={onClose}
            className="p-1 text-slate-400 hover:text-slate-600 rounded-lg hover:bg-slate-100"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="space-y-4 text-xs text-slate-700 leading-relaxed">
          <div className="p-4 bg-teal-50 border border-teal-200 rounded-xl space-y-2">
            <h4 className="font-bold text-teal-900 text-sm flex items-center gap-1.5">
              <ShieldCheck className="w-4 h-4 text-teal-600" />
              PrimerScope の基本理念
            </h4>
            <p>
              PrimerScope は、ウイルス検出用プライマーの配列適合性、3'末端ミスマッチ、予測アンプリコン切り出しをIn-silico上で高速に検証するプラットフォームです。
              本ツールは「走る・走らない」を断定せず、ミスマッチ位置やTm値などの客観的根拠を提供することで研究者の意思決定を支援します。
            </p>
          </div>

          <div className="space-y-2">
            <h4 className="font-bold text-slate-900 text-sm">
              入力配列について
            </h4>
            <ul className="list-disc list-inside space-y-1 pl-1 text-slate-600">
              <li>
                <strong>Forward Primer:</strong> 5' → 3' で入力してください。
              </li>
              <li>
                <strong>Reverse Primer:</strong> 5' → 3' でそのまま入力してください。システム内部で自動的に逆相補配列を生成して結合を探索します。
              </li>
              <li>
                <strong>対象配列:</strong> FASTA形式（ヘッダー &gt; 付き）または生の塩基配列を直接貼り付けるか、FASTAファイルをアップロードしてください。Multi-FASTAにも完全対応しています。
              </li>
              <li>
                <strong>IUPAC曖昧塩基:</strong> R, Y, S, W, K, M, B, D, H, V, N を完全にサポートしています。
              </li>
            </ul>
          </div>

          <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl space-y-2">
            <h4 className="font-bold text-amber-900 text-sm flex items-center gap-1.5">
              <AlertTriangle className="w-4 h-4 text-amber-600" />
              免責事項（In-silico 解析に関する注意事項）
            </h4>
            <p className="text-amber-800">
              実際のPCR反応の成功には、塩基配列の一致度だけでなく、核酸抽出純度、テンプレート濃度、酵素試薬、アニーリング温度、反応阻害物質、高次構造など多くの要因が影響します。
              本ツールの解析結果はIn-silico予測であり、実際の実験的増幅を保証するものではありません。
            </p>
          </div>
        </div>

        <div className="pt-3 border-t border-slate-100 flex justify-end">
          <button
            onClick={onClose}
            className="px-5 py-2 bg-teal-600 hover:bg-teal-700 text-white font-semibold text-xs rounded-lg transition-colors"
          >
            閉じる
          </button>
        </div>
      </div>
    </div>
  );
};
